"""Automata engine: DFA and NFA simulation over an input string, with a
full step-by-step trace of state transitions."""


class AutomatonError(Exception):
    pass


def parse_transitions(text):
    """Parses transitions like 'q0,0->q1; q0,1->q0; q1,0->q1; q1,1->q0'
    into {(state, symbol): [target_states]} — a list of targets to support
    both DFA (exactly one target) and NFA (zero or more targets,
    including epsilon transitions written as 'q0,eps->q1')."""
    text = (text or "").strip()
    if not text:
        raise AutomatonError("No transitions provided.")
    transitions = {}
    for raw in text.split(";"):
        raw = raw.strip()
        if not raw:
            continue
        if "->" not in raw:
            raise AutomatonError(f"Invalid transition '{raw}' — expected format 'state,symbol->state'.")
        left, right = raw.split("->", 1)
        left, right = left.strip(), right.strip()
        if "," not in left:
            raise AutomatonError(f"Invalid transition '{raw}' — expected 'state,symbol->state'.")
        state, symbol = [x.strip() for x in left.split(",", 1)]
        targets = [t.strip() for t in right.split(",") if t.strip()]
        if not state or not symbol or not targets:
            raise AutomatonError(f"Invalid transition '{raw}' — missing state, symbol, or target.")
        transitions.setdefault((state, symbol), [])
        for t in targets:
            if t not in transitions[(state, symbol)]:
                transitions[(state, symbol)].append(t)
    return transitions


def simulate_dfa(states, alphabet, transitions, start, accepting, input_string):
    if start not in states:
        raise AutomatonError(f"Start state '{start}' is not in the declared states.")
    for a in accepting:
        if a not in states:
            raise AutomatonError(f"Accepting state '{a}' is not in the declared states.")

    current = start
    trace = [{"step": 0, "state": current, "symbol": None, "remaining": input_string}]
    for i, symbol in enumerate(input_string):
        if symbol not in alphabet:
            raise AutomatonError(f"Symbol '{symbol}' at position {i} is not in the alphabet {alphabet}.")
        key = (current, symbol)
        if key not in transitions or not transitions[key]:
            return {
                "accepted": False, "trace": trace, "final_state": current,
                "reason": f"No transition defined from state '{current}' on symbol '{symbol}' \u2014 input is rejected.",
            }
        if len(transitions[key]) > 1:
            raise AutomatonError(f"State '{current}' on symbol '{symbol}' has multiple targets "
                                  f"{transitions[key]} \u2014 that's non-deterministic; use the NFA simulator instead.")
        current = transitions[key][0]
        trace.append({"step": i + 1, "state": current, "symbol": symbol, "remaining": input_string[i+1:]})

    accepted = current in accepting
    return {"accepted": accepted, "trace": trace, "final_state": current,
            "reason": None if accepted else f"Input consumed, but final state '{current}' is not accepting."}


def simulate_nfa(states, alphabet, transitions, start, accepting, input_string):
    """Tracks the *set* of all states reachable at each step (the standard
    subset-construction-style simulation), including epsilon closures."""
    if start not in states:
        raise AutomatonError(f"Start state '{start}' is not in the declared states.")

    def epsilon_closure(state_set):
        closure = set(state_set)
        stack = list(state_set)
        while stack:
            s = stack.pop()
            for target in transitions.get((s, "eps"), []):
                if target not in closure:
                    closure.add(target)
                    stack.append(target)
        return closure

    current_set = epsilon_closure({start})
    trace = [{"step": 0, "states": sorted(current_set), "symbol": None}]

    for i, symbol in enumerate(input_string):
        if symbol not in alphabet:
            raise AutomatonError(f"Symbol '{symbol}' at position {i} is not in the alphabet {alphabet}.")
        next_set = set()
        for s in current_set:
            for target in transitions.get((s, symbol), []):
                next_set.add(target)
        next_set = epsilon_closure(next_set)
        trace.append({"step": i + 1, "states": sorted(next_set), "symbol": symbol})
        current_set = next_set
        if not current_set:
            return {"accepted": False, "trace": trace, "final_states": [],
                    "reason": "No reachable states remain \u2014 input is rejected."}

    accepted = any(s in accepting for s in current_set)
    return {"accepted": accepted, "trace": trace, "final_states": sorted(current_set),
            "reason": None if accepted else f"Reachable states {sorted(current_set)} include no accepting state."}
