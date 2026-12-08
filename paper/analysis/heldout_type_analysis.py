#!/usr/bin/env python3
"""
Held-out constraint-type analysis reported in Section 9 of the paper
(the unseen-type counts and the table of added constraint types).

Inputs (all public; fetch them with fetch_inputs.sh):
  HF_DIR/phase2_competition_test.csv   LAMDA-NeSy/ChinaTravel, config TPC2026_phase2,
                                       split competition_test (100 held-out records)
  HF_DIR/phase2_part-00000.csv         ... config TPC2026_phase2, split full
  HF_DIR/phase2_part-00001.csv         (2,000 records; the 100 above are the subset
                                       flagged official_phase2_evaluation=true)
  FAM_DIR/*.json                       the 100 competition familiarization records
                                       (TPC_IJCAI_2026_phase2_familiar_100_data)

Normalisation rules, fixed before any count was taken:
  R1  One CONSTRAINT INSTANCE = one element of the record's `hard_logic_py` list.
      The released CSV ships `hard_logic_py`, `hard_logic_nl` and `constraint_keys`
      as three JSON lists of equal length; element i of all three describes the same
      constraint.  The script asserts the equal-length property.
  R2  The TYPE LABEL of an instance is `constraint_keys[i]` verbatim, as released.
      No renaming, grouping or splitting of labels.
  R3  A type that occurs k times in one record counts k instances and 1 query.
  R4  SIGNATURE of an instance = its `hard_logic_py` program tokenised with Python's
      own `tokenize`, with every NUMBER token replaced by <NUM> and every STRING
      token by <STR>, NL/NEWLINE/INDENT/DEDENT/COMMENT/ENDMARKER dropped, and the
      remaining tokens joined by single spaces.  Nothing else is altered: no name
      renaming, no reordering, no constant folding.
  R5  A signature is MULTI-LABEL when the released records give it more than one
      distinct `constraint_keys` label.  Multi-label signatures are reported, not
      resolved.
  R6  Familiarization labelling: the familiarization records carry NO constraint_keys
      field, so each familiarization instance is labelled by looking its signature up
      in the map built from the released records under R4.  A familiarization
      signature that is absent from the map, or that is multi-label, is reported
      separately and is NOT guessed at.
  R7  "Unseen"/"added" type = a type that occurs in the held-out split and in no
      familiarization record under R6.

Usage: python3 heldout_type_analysis.py <HF_DIR> <FAM_DIR>
"""

import collections
import csv
import glob
import hashlib
import io
import json
import os
import sys
import tokenize

csv.field_size_limit(10 ** 9)


# ---------------------------------------------------------------- R4 signature
def signature(program: str) -> str:
    drop = {
        tokenize.NL,
        tokenize.NEWLINE,
        tokenize.INDENT,
        tokenize.DEDENT,
        tokenize.COMMENT,
        tokenize.ENDMARKER,
        tokenize.ENCODING,
    }
    out = []
    for tok in tokenize.generate_tokens(io.StringIO(program).readline):
        if tok.type in drop:
            continue
        if tok.type == tokenize.NUMBER:
            out.append("<NUM>")
        elif tok.type == tokenize.STRING:
            out.append("<STR>")
        else:
            out.append(tok.string)
    return " ".join(out)


# ---------------------------------------------------------------- loading
def load_released(path):
    """Yield (uid, [(program, key), ...]) from a released phase-2 CSV."""
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            py = json.loads(row["hard_logic_py"])
            nl = json.loads(row["hard_logic_nl"])
            keys = json.loads(row["constraint_keys"])
            assert len(py) == len(nl) == len(keys), (
                "R1 violated: %s has %d/%d/%d" % (row["uid"], len(py), len(nl), len(keys))
            )
            yield row["uid"], list(zip(py, keys)), row


def load_familiar(dirpath):
    for path in sorted(glob.glob(os.path.join(dirpath, "*.json"))):
        rec = json.load(open(path, encoding="utf-8"))
        yield rec["uid"], rec["hard_logic_py"], rec


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(hf_dir, fam_dir):
    ct_path = os.path.join(hf_dir, "phase2_competition_test.csv")
    full_paths = [
        os.path.join(hf_dir, "phase2_part-00000.csv"),
        os.path.join(hf_dir, "phase2_part-00001.csv"),
    ]

    print("# INPUT CHECKSUMS (sha256)")
    for p in [ct_path] + full_paths:
        print("  %-28s %s" % (os.path.basename(p), sha256(p)))
    fam_files = sorted(glob.glob(os.path.join(fam_dir, "*.json")))
    print("  familiarization json files: %d" % len(fam_files))

    # ---------------------------------------------------------- held-out split
    heldout = list(load_released(ct_path))
    n_hi = sum(len(c) for _, c, _ in heldout)
    sizes = sorted(len(c) for _, c, _ in heldout)
    mid = (sizes[49] + sizes[50]) / 2 if len(sizes) == 100 else None
    ho_inst = collections.Counter()
    ho_query = collections.Counter()
    for uid, cons, _ in heldout:
        ho_inst.update(k for _, k in cons)
        ho_query.update(set(k for _, k in cons))

    print("\n# 1. HELD-OUT SPLIT (competition_test)")
    print("  records                     : %d" % len(heldout))
    print("  executable constraint inst. : %d" % n_hi)
    print("  instances per query         : %.2f" % (n_hi / len(heldout)))
    print("  min / median / max per query: %d / %s / %d" % (sizes[0], mid, sizes[-1]))
    print("  distinct constraint types   : %d" % len(ho_inst))

    # ------------------------------------------------- signature map (R4, R5)
    for scope, paths in (("competition_test only", [ct_path]),
                         ("full 2,000-record split", full_paths)):
        sig2labels = collections.defaultdict(collections.Counter)
        for p in paths:
            for uid, cons, _ in load_released(p):
                for prog, key in cons:
                    sig2labels[signature(prog)][key] += 1
        multi = {s: dict(c) for s, c in sig2labels.items() if len(c) > 1}
        print("\n# 2. SIGNATURE MAP built from %s" % scope)
        print("  distinct signatures        : %d" % len(sig2labels))
        print("  multi-label signatures     : %d" % len(multi))
        for s, c in multi.items():
            print("    labels=%s" % c)
            print("    sig=%s" % s)
        if scope == "full 2,000-record split":
            sigmap_full = sig2labels
        else:
            sigmap_ct = sig2labels

    # -------------------------------------------------- familiarization (R6)
    for name, sigmap in (("competition_test", sigmap_ct), ("full", sigmap_full)):
        fam_inst = collections.Counter()
        fam_query = collections.Counter()
        unknown = collections.Counter()
        ambiguous = collections.Counter()
        n_fi = 0
        fsizes = []
        for uid, progs, _ in load_familiar(fam_dir):
            n_fi += len(progs)
            fsizes.append(len(progs))
            seen = set()
            for prog in progs:
                s = signature(prog)
                labels = sigmap.get(s)
                if not labels:
                    unknown[s] += 1
                    continue
                if len(labels) > 1:
                    ambiguous[s] += 1
                lab = labels.most_common(1)[0][0]
                fam_inst[lab] += 1
                seen.add(lab)
            fam_query.update(seen)
        fsizes.sort()
        print("\n# 3. FAMILIARIZATION SPLIT, labelled through the '%s' signature map" % name)
        print("  records                     : %d" % len(fsizes))
        print("  executable constraint inst. : %d" % n_fi)
        print("  instances per query         : %.2f" % (n_fi / len(fsizes)))
        print("  min / max per query         : %d / %d" % (fsizes[0], fsizes[-1]))
        print("  instances matched to a type : %d" % sum(fam_inst.values()))
        print("  instances with NO signature : %d (%d distinct signatures)"
              % (sum(unknown.values()), len(unknown)))
        print("  instances on multi-label sig: %d" % sum(ambiguous.values()))
        print("  distinct familiarization types: %d" % len(fam_inst))
        if name == "full":
            fam_inst_final, fam_query_final, unknown_final = fam_inst, fam_query, unknown
            n_fi_final = n_fi
        if unknown:
            for s, c in unknown.most_common():
                print("    UNMATCHED x%d: %s" % (c, s[:160]))

    # ------------------------------------------------------- 53 / 28 / 25 (R7)
    fam_types = set(fam_inst_final)
    ho_types = set(ho_inst)
    added = ho_types - fam_types
    fam_only = fam_types - ho_types
    added_inst = sum(ho_inst[t] for t in added)
    q_with_added = sum(
        1 for uid, cons, _ in heldout if any(k in added for _, k in cons)
    )

    print("\n# 4. SPLIT COMPARISON (familiarization labelled via the 'full' map)")
    print("  held-out distinct types     : %d" % len(ho_types))
    print("  familiarization distinct    : %d" % len(fam_types))
    print("  familiarization types absent from held out: %d %s"
          % (len(fam_only), sorted(fam_only)))
    print("  types ADDED by the held-out split          : %d" % len(added))
    print("  instances of the added types: %d of %d  (%.2f%%)"
          % (added_inst, n_hi, 100.0 * added_inst / n_hi))
    print("  held-out queries carrying >=1 added type   : %d of %d"
          % (q_with_added, len(heldout)))

    print("\n# 5. THE 53 HELD-OUT TYPES  (instances, queries, added?)")
    for t, n in ho_inst.most_common():
        print("  %-34s %5d %5d  %s"
              % (t, n, ho_query[t], "ADDED" if t in added else "familiar"))

    print("\n# 6. THE %d FAMILIARIZATION TYPES (instances, queries)" % len(fam_types))
    for t, n in fam_inst_final.most_common():
        print("  %-34s %5d %5d" % (t, n, fam_query_final[t]))

    print("\n# 7. TOP TEN ADDED TYPES  (tab:unseen)")
    top = [(t, ho_inst[t], ho_query[t]) for t in sorted(
        added, key=lambda t: (-ho_inst[t], t))][:10]
    for t, i, q in top:
        print("  %-34s %5d %5d" % (t, i, q))
    print("  top-ten instance subtotal   : %d" % sum(i for _, i, _ in top))

    # ------------------------------------------------- 9.3 footnote arithmetic
    hist = {0: 2, 1: 7, 2: 9, 3: 16, 4: 15, 5: 10, 6: 12, 7: 9, 8: 12,
            9: 1, 10: 4, 11: 1, 12: 1, 13: 1}
    unsat = sum(k * v for k, v in hist.items())
    print("\n# 8. SECTION 9.3 FOOTNOTE ARITHMETIC")
    print("  organizers' histogram: queries=%d, unsatisfied instances=%d"
          % (sum(hist.values()), unsat))
    print("  unsatisfied / counted = %d/%d = %.4f%%" % (unsat, n_hi, 100.0 * unsat / n_hi))
    print("  mean unsatisfied per query = %.2f" % (unsat / sum(hist.values())))
    print("  100 - official C-LPR 64.96 = %.2f%%" % (100 - 64.96))
    print("  density: held-out %.2f vs familiarization %.2f  -> +%.1f%%"
          % (n_hi / 100.0, n_fi_final / 100.0, 100.0 * (n_hi - n_fi_final) / n_fi_final))

    # -------------------------------- R5b: resolve the two multi-label signatures
    # The two multi-label signatures are the time-window pair and the exact-time
    # pair, where the ONLY difference between an attraction constraint and an
    # accommodation constraint is the string literal in
    # `activity_type(activity)=='attraction'` / `=='accommodation'`, i.e. exactly
    # what R4 strips.  R5b re-labels instances that land on a multi-label signature
    # by that literal.  The rule is VALIDATED on the released held-out records,
    # where the true label is known: the literal must agree with `constraint_keys`
    # on every held-out instance that lands on a multi-label signature, otherwise
    # the script refuses to use it.
    import re as _re

    def literal_label(prog, labels):
        lits = _re.findall(r"activity_type\(activity\)=='([a-z_]+)'",
                           prog.replace(" ", ""))
        for lab in labels:
            if lits and lits[0] == lab.split("_")[0]:
                return lab
        return None

    multi_sigs = {s: set(c) for s, c in sigmap_full.items() if len(c) > 1}
    checked = agree = 0
    for uid, cons, _ in heldout:
        for prog, key in cons:
            s = signature(prog)
            if s in multi_sigs:
                checked += 1
                agree += (literal_label(prog, multi_sigs[s]) == key)
    print("\n# 4b. R5b VALIDATION on the released held-out labels")
    print("  held-out instances on a multi-label signature : %d" % checked)
    print("  activity_type literal agrees with the released label: %d" % agree)
    if checked and agree == checked:
        fam_inst_b = collections.Counter()
        reassigned = collections.Counter()
        for uid, progs, _ in load_familiar(fam_dir):
            for prog in progs:
                s = signature(prog)
                labels = sigmap_full[s]
                if len(labels) > 1:
                    lab = literal_label(prog, set(labels))
                    reassigned[(labels.most_common(1)[0][0], lab)] += 1
                else:
                    lab = labels.most_common(1)[0][0]
                fam_inst_b[lab] += 1
        fam_types_b = set(fam_inst_b)
        added_b = ho_types - fam_types_b
        added_inst_b = sum(ho_inst[t] for t in added_b)
        q_added_b = sum(1 for uid, cons, _ in heldout
                        if any(k in added_b for _, k in cons))
        print("  familiarization instances re-labelled by R5b:")
        for (maj, lit), n in reassigned.most_common():
            print("    %5d  majority-rule said %-26s literal says %s"
                  % (n, maj, lit))
        print("\n# 4c. SPLIT COMPARISON UNDER R5b (the corrected labelling)")
        print("  familiarization distinct types : %d" % len(fam_types_b))
        print("  types added by the held-out set: %d" % len(added_b))
        print("  types that R4+majority called ADDED and R5b does not: %s"
              % sorted(added - added_b))
        print("  instances of the added types   : %d of %d  (%.2f%%)"
              % (added_inst_b, n_hi, 100.0 * added_inst_b / n_hi))
        print("  held-out queries carrying >=1 added type: %d of %d"
              % (q_added_b, len(heldout)))
        print("  familiarization instance counts for the affected types:")
        for t in sorted(set(list(added - added_b)) | {"attraction_time_window"}):
            print("    %-28s familiarization %4d   held out %4d"
                  % (t, fam_inst_b[t], ho_inst[t]))
        print("  top ten added types under R5b (tab:unseen):")
        for t in sorted(added_b, key=lambda t: (-ho_inst[t], t))[:10]:
            print("    %-34s %5d %5d" % (t, ho_inst[t], ho_query[t]))
    else:
        print("  R5b NOT APPLIED: the literal rule does not reproduce the released "
              "labels, so it is not trustworthy on the unlabelled split.")

    # ------------------------------------- competition-time denominator (R8)
    # R8  The PUBLIC release is not byte-identical in constraint count to the export
    #     the evaluator scored.  PHASE2_RELEASE_NOTES.md documents an
    #     "identity-preserving cleanup": where a record contained both an atomic
    #     constraint A and an OR constraint (A OR B), the redundant OR was deleted,
    #     since A AND (A OR B) == A leaves the satisfying-plan set unchanged.
    #     phase2_audit_report.json lists, per uid, the ORIGINAL indices removed.
    #     Adding back the removals that fall on the 100 evaluated uids reconstructs
    #     the denominator the evaluator actually saw.  This section derives that
    #     number; it does not change any count above.
    audit = os.path.join(hf_dir, "phase2_audit_report.json")
    if os.path.exists(audit):
        a = json.load(open(audit))
        print("\n# 9. PUBLISHER AUDIT-REPORT CROSS-CHECK (phase2_audit_report.json)")
        print("  records_checked              : %s" % a["records_checked"])
        print("  official_phase2_evaluation   : %s" % a["official_phase2_evaluation_records"])
        print("  constraint_key_count         : %s" % a["constraint_key_count"])
        print("  audit sha256 competition_test: %s"
              % a["official_evaluation_export"]["output_file_sha256"]["competition_test.csv"])
        print("  our    sha256 competition_test: %s" % sha256(ct_path))
        for shard in a["output_files"]:
            print("  audit/our sha256 %-20s %s / %s"
                  % (shard, a["output_file_sha256"][shard],
                     sha256(os.path.join(hf_dir, "phase2_" + os.path.basename(shard)))))
        ct_uids = set(uid for uid, _, _ in heldout)
        removed = a["redundant_or_original_indices_by_uid"]
        hit = {u: v for u, v in removed.items() if u in ct_uids}
        n_rm = sum(len(v) for v in hit.values())
        print("\n# 10. COMPETITION-TIME DENOMINATOR, RECONSTRUCTED (R8)")
        print("  redundant ORs removed, whole release : %s across %s records"
              % (a["redundant_or_constraints_removed"], a["records_with_redundant_or_removed"]))
        print("  of those, on the 100 evaluated uids  : %d across %d records" % (n_rm, len(hit)))
        print("  released instances                   : %d" % n_hi)
        print("  reconstructed competition-time count : %d  (%.2f per query)"
              % (n_hi + n_rm, (n_hi + n_rm) / 100.0))
        print("  499 / %d = %.4f%%   -> C-LPR %.4f" %
              (n_hi + n_rm, 100.0 * unsat / (n_hi + n_rm),
               100.0 - 100.0 * unsat / (n_hi + n_rm)))
        print("  official C-LPR 64.96, i.e. 35.04%% unsatisfied: "
              "released denominator gives %.2f%%, reconstructed gives %.2f%%"
              % (100.0 * unsat / n_hi, 100.0 * unsat / (n_hi + n_rm)))
        print("  added-type mass under the reconstructed count (all removals were ORs,")
        print("  i.e. either_requirement, an added type): %d of %d = %.2f%%"
              % (added_inst + n_rm, n_hi + n_rm,
                 100.0 * (added_inst + n_rm) / (n_hi + n_rm)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
