"""
Logic Circuits engine: combinational circuit building blocks.

These are well-defined digital-logic components with standard, provably
correct truth tables and boolean expressions (not derived from user input —
generated directly from the textbook definitions, so there's no risk of a
parsing bug producing a wrong circuit).
"""


def half_adder():
    """Inputs A, B. Outputs Sum = A XOR B, Carry = A AND B."""
    rows = []
    for a in (0, 1):
        for b in (0, 1):
            s = a ^ b
            c = a & b
            rows.append({"A": a, "B": b, "Sum": s, "Carry": c})
    return {
        "name": "Half Adder", "rows": rows,
        "sum_expr": "Sum = A \u2295 B", "carry_expr": "Carry = A \u00b7 B",
    }


def full_adder():
    """Inputs A, B, Cin. Outputs Sum = A XOR B XOR Cin,
    Cout = (A AND B) OR (Cin AND (A XOR B))."""
    rows = []
    for a in (0, 1):
        for b in (0, 1):
            for cin in (0, 1):
                s = a ^ b ^ cin
                cout = (a & b) | (cin & (a ^ b))
                rows.append({"A": a, "B": b, "Cin": cin, "Sum": s, "Cout": cout})
    return {
        "name": "Full Adder", "rows": rows,
        "sum_expr": "Sum = A \u2295 B \u2295 Cin",
        "carry_expr": "Cout = (A\u00b7B) + (Cin\u00b7(A\u2295B))",
    }


def half_subtractor():
    """Inputs A, B. Outputs Diff = A XOR B, Borrow = (NOT A) AND B."""
    rows = []
    for a in (0, 1):
        for b in (0, 1):
            d = a ^ b
            borrow = (1 - a) & b
            rows.append({"A": a, "B": b, "Diff": d, "Borrow": borrow})
    return {
        "name": "Half Subtractor", "rows": rows,
        "diff_expr": "Diff = A \u2295 B", "borrow_expr": "Borrow = A' \u00b7 B",
    }


def full_subtractor():
    """Inputs A, B, Bin. Outputs Diff = A XOR B XOR Bin,
    Bout = (A' AND B) OR (A' AND Bin) OR (B AND Bin)  [equivalently
    (NOT A AND (B XOR Bin)) OR (B AND Bin)]."""
    rows = []
    for a in (0, 1):
        for b in (0, 1):
            for bin_ in (0, 1):
                d = a ^ b ^ bin_
                bout = ((1 - a) & b) | ((1 - a) & bin_) | (b & bin_)
                rows.append({"A": a, "B": b, "Bin": bin_, "Diff": d, "Bout": bout})
    return {
        "name": "Full Subtractor", "rows": rows,
        "diff_expr": "Diff = A \u2295 B \u2295 Bin",
        "borrow_expr": "Bout = (A'\u00b7B) + (A'\u00b7Bin) + (B\u00b7Bin)",
    }


def mux_2to1():
    """2-to-1 multiplexer: inputs I0, I1, select S. Output Y = I0 if S=0 else I1."""
    rows = []
    for i0 in (0, 1):
        for i1 in (0, 1):
            for s in (0, 1):
                y = i1 if s else i0
                rows.append({"I0": i0, "I1": i1, "S": s, "Y": y})
    return {"name": "2-to-1 Multiplexer", "rows": rows,
            "expr": "Y = S'\u00b7I0 + S\u00b7I1"}


def demux_1to2():
    """1-to-2 demultiplexer: input I, select S. Outputs Y0, Y1."""
    rows = []
    for i in (0, 1):
        for s in (0, 1):
            y0 = i if s == 0 else 0
            y1 = i if s == 1 else 0
            rows.append({"I": i, "S": s, "Y0": y0, "Y1": y1})
    return {"name": "1-to-2 Demultiplexer", "rows": rows,
            "expr": "Y0 = S'\u00b7I,  Y1 = S\u00b7I"}


def encoder_4to2():
    """4-to-2 priority encoder: 4 inputs (D0-D3, at most one active),
    2-bit binary output encoding which input is active."""
    rows = []
    for d0 in (0, 1):
        for d1 in (0, 1):
            for d2 in (0, 1):
                for d3 in (0, 1):
                    active = [i for i, d in enumerate([d0, d1, d2, d3]) if d == 1]
                    if len(active) != 1:
                        y1, y0, valid = 0, 0, 0  # undefined for this simple (non-priority) encoder
                    else:
                        idx = active[0]
                        y1, y0, valid = (idx >> 1) & 1, idx & 1, 1
                    rows.append({"D0": d0, "D1": d1, "D2": d2, "D3": d3,
                                 "Y1": y1, "Y0": y0, "Valid": valid})
    return {
        "name": "4-to-2 Encoder", "rows": rows,
        "expr": "Y1 = D2 + D3,  Y0 = D1 + D3  (valid only when exactly one Di = 1)",
        "note": "A plain (non-priority) encoder is undefined when 0 or 2+ inputs are active "
                "simultaneously — the Valid column flags exactly those rows.",
    }


def decoder_2to4():
    """2-to-4 decoder: 2-bit input (A1,A0), one-hot 4-bit output where
    exactly the line matching the binary input is 1."""
    rows = []
    for a1 in (0, 1):
        for a0 in (0, 1):
            idx = (a1 << 1) | a0
            outs = [1 if i == idx else 0 for i in range(4)]
            rows.append({"A1": a1, "A0": a0,
                         "Y0": outs[0], "Y1": outs[1], "Y2": outs[2], "Y3": outs[3]})
    return {
        "name": "2-to-4 Decoder", "rows": rows,
        "expr": "Y0=A1'A0', Y1=A1'A0, Y2=A1A0', Y3=A1A0  (exactly one output is 1)",
    }


CIRCUITS = {
    "half_adder": half_adder,
    "full_adder": full_adder,
    "half_subtractor": half_subtractor,
    "full_subtractor": full_subtractor,
    "mux": mux_2to1,
    "demux": demux_1to2,
    "encoder": encoder_4to2,
    "decoder": decoder_2to4,
}
