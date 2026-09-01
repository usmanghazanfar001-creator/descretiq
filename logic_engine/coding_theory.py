"""Coding Theory engine: Hamming distance, parity checking, and the
Hamming(7,4) error-correcting code (encode, detect, and correct a
single-bit error)."""


class CodingError(Exception):
    pass


def hamming_distance(a, b):
    if len(a) != len(b):
        raise CodingError(f"Strings must be the same length to compute Hamming distance "
                           f"(got {len(a)} and {len(b)}).")
    if not all(c in "01" for c in a + b):
        raise CodingError("Both strings must be binary (only 0s and 1s).")
    diff_positions = [i for i in range(len(a)) if a[i] != b[i]]
    return {"distance": len(diff_positions), "diff_positions": diff_positions}


def even_parity_bit(bits):
    if not all(c in "01" for c in bits):
        raise CodingError("Input must be binary (only 0s and 1s).")
    ones = bits.count("1")
    parity = "0" if ones % 2 == 0 else "1"
    return {"parity_bit": parity, "codeword": bits + parity,
            "steps": [f"{ones} one(s) in '{bits}' \u2014 {'even' if ones % 2 == 0 else 'odd'}, "
                      f"so the even-parity bit is {parity}."]}


def check_parity(codeword):
    if not all(c in "01" for c in codeword):
        raise CodingError("Codeword must be binary.")
    ones = codeword.count("1")
    valid = ones % 2 == 0
    return {"valid": valid, "ones_count": ones,
            "reason": "Even number of 1s \u2014 no single-bit error detected." if valid
                      else "Odd number of 1s \u2014 a (single-bit) error is detected."}


# Hamming(7,4): 4 data bits d1 d2 d3 d4 -> 7-bit codeword with 3 parity bits.
# Standard bit positions (1-indexed): 1=p1, 2=p2, 3=d1, 4=p3, 5=d2, 6=d3, 7=d4
# p1 covers positions 1,3,5,7 ; p2 covers 2,3,6,7 ; p3 covers 4,5,6,7

def hamming_encode(data4):
    if len(data4) != 4 or not all(c in "01" for c in data4):
        raise CodingError("Provide exactly 4 data bits (0s and 1s) for Hamming(7,4).")
    d1, d2, d3, d4 = data4
    pos = {3: d1, 5: d2, 6: d3, 7: d4}
    p1 = str((int(pos[3]) + int(pos[5]) + int(pos[7])) % 2)
    p2 = str((int(pos[3]) + int(pos[6]) + int(pos[7])) % 2)
    p3 = str((int(pos[5]) + int(pos[6]) + int(pos[7])) % 2)
    pos[1], pos[2], pos[4] = p1, p2, p3
    codeword = "".join(pos[i] for i in range(1, 8))
    steps = [
        f"Data bits placed at positions 3,5,6,7: d1={d1}(pos3), d2={d2}(pos5), d3={d3}(pos6), d4={d4}(pos7).",
        f"p1 (covers 1,3,5,7) = d1\u2295d2\u2295d4 = {d1}\u2295{d2}\u2295{d4} = {p1} -> position 1.",
        f"p2 (covers 2,3,6,7) = d1\u2295d3\u2295d4 = {d1}\u2295{d3}\u2295{d4} = {p2} -> position 2.",
        f"p3 (covers 4,5,6,7) = d2\u2295d3\u2295d4 = {d2}\u2295{d3}\u2295{d4} = {p3} -> position 4.",
        f"Codeword (positions 1-7): {codeword}",
    ]
    return {"codeword": codeword, "steps": steps}


def hamming_decode(codeword7):
    if len(codeword7) != 7 or not all(c in "01" for c in codeword7):
        raise CodingError("Provide exactly 7 bits (0s and 1s) for a Hamming(7,4) codeword.")
    bits = {i: int(codeword7[i-1]) for i in range(1, 8)}

    c1 = (bits[1] + bits[3] + bits[5] + bits[7]) % 2
    c2 = (bits[2] + bits[3] + bits[6] + bits[7]) % 2
    c3 = (bits[4] + bits[5] + bits[6] + bits[7]) % 2
    error_position = c1 * 1 + c2 * 2 + c3 * 4

    steps = [
        f"Check c1 (positions 1,3,5,7): {bits[1]}\u2295{bits[3]}\u2295{bits[5]}\u2295{bits[7]} = {c1}",
        f"Check c2 (positions 2,3,6,7): {bits[2]}\u2295{bits[3]}\u2295{bits[6]}\u2295{bits[7]} = {c2}",
        f"Check c3 (positions 4,5,6,7): {bits[4]}\u2295{bits[5]}\u2295{bits[6]}\u2295{bits[7]} = {c3}",
        f"Error syndrome = c3 c2 c1 (binary) = {c3}{c2}{c1} = position {error_position}"
        + (" (0 = no error)." if error_position == 0 else "."),
    ]

    corrected_bits = dict(bits)
    if error_position != 0:
        corrected_bits[error_position] = 1 - corrected_bits[error_position]
        steps.append(f"Flip bit at position {error_position} to correct the error.")
    corrected_codeword = "".join(str(corrected_bits[i]) for i in range(1, 8))

    data = "".join(str(corrected_bits[i]) for i in (3, 5, 6, 7))
    steps.append(f"Extract data bits from positions 3,5,6,7 of the corrected codeword: {data}")

    return {
        "error_position": error_position,
        "corrected_codeword": corrected_codeword,
        "data_bits": data,
        "steps": steps,
    }
