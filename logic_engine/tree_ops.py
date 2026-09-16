"""Trees engine: tree property verification and binary tree traversals."""
from logic_engine import graph_ops as gops


class TreeError(Exception):
    pass


def is_tree(graph):
    """A graph is a tree iff it is connected and has exactly |V|-1 edges
    (equivalently: connected and acyclic)."""
    n = len(graph["vertices"])
    e = len(graph["edges"])
    connected = gops.is_connected(graph)
    edge_condition = (e == n - 1)
    is_tree_result = connected and edge_condition
    reasons = []
    if not connected:
        reasons.append("graph is not connected")
    if not edge_condition:
        reasons.append(f"has {e} edges, but a tree on {n} vertices needs exactly {n-1}")

    steps = [
        f"Easy method \u2014 a graph is a tree iff it is (1) connected and (2) has exactly "
        f"|V|-1 edges (no extra edges to form a cycle).",
        f"Count vertices and edges: |V| = {n}, |E| = {e}. Required edges for a tree = "
        f"|V|-1 = {n - 1}.",
        f"Edge count check: {e} {'==' if edge_condition else '!='} {n - 1} "
        f"\u2192 {'passes' if edge_condition else 'fails'}.",
        f"Connectivity check (can every vertex reach every other vertex?): "
        f"{'connected' if connected else 'NOT connected'} \u2192 "
        f"{'passes' if connected else 'fails'}.",
        f"Both conditions {'hold' if is_tree_result else 'do not both hold'} "
        f"\u2192 {'this IS a tree.' if is_tree_result else 'this is NOT a tree (' + '; '.join(reasons) + ').'}",
    ]

    return {
        "is_tree": is_tree_result,
        "vertex_count": n,
        "edge_count": e,
        "required_edges": n - 1,
        "connected": connected,
        "reasons": reasons,
        "steps": steps,
    }


def parse_level_order(text):
    """Parses a level-order binary tree spec like '1,2,3,,5,,6' where an
    empty slot means "no child", into a nested node structure. Follows the
    standard level-order (breadth-first) construction: index 0 is the
    root; for a node at list-position i, its children are the next two
    unfilled slots read left-to-right."""
    raw = [x.strip() for x in text.split(",")]
    if not raw or raw[0] == "":
        raise TreeError("Tree is empty.")

    class Node:
        def __init__(self, val):
            self.val = val
            self.left = None
            self.right = None

    root = Node(raw[0])
    queue = [root]
    i = 1
    while queue and i < len(raw):
        node = queue.pop(0)
        if i < len(raw):
            if raw[i] != "":
                node.left = Node(raw[i])
                queue.append(node.left)
            i += 1
        if i < len(raw):
            if raw[i] != "":
                node.right = Node(raw[i])
                queue.append(node.right)
            i += 1
    return root


def traversals(root):
    pre, ino, post = [], [], []
    steps = [
        "Easy method \u2014 all three traversals visit left subtree, then node, then right "
        "subtree, but write the node down at a different point:",
        "Preorder: write node \u2192 go left \u2192 go right (node comes first).",
        "Inorder: go left \u2192 write node \u2192 go right (node comes in the middle).",
        "Postorder: go left \u2192 go right \u2192 write node (node comes last).",
    ]

    def visit(node, depth=0):
        if node is None:
            return
        pre.append(node.val)
        steps.append(f"{'  ' * depth}Visit {node.val}: preorder records it now \u2192 "
                     f"[{', '.join(str(x) for x in pre)}].")
        visit(node.left, depth + 1)
        ino.append(node.val)
        steps.append(f"{'  ' * depth}Back at {node.val} after left subtree: inorder records "
                     f"it now \u2192 [{', '.join(str(x) for x in ino)}].")
        visit(node.right, depth + 1)
        post.append(node.val)
        steps.append(f"{'  ' * depth}Back at {node.val} after right subtree: postorder records "
                     f"it now \u2192 [{', '.join(str(x) for x in post)}].")

    visit(root)
    steps.append(f"Final \u2014 Preorder: {' \u2192 '.join(str(x) for x in pre)}. "
                 f"Inorder: {' \u2192 '.join(str(x) for x in ino)}. "
                 f"Postorder: {' \u2192 '.join(str(x) for x in post)}.")
    return {"preorder": pre, "inorder": ino, "postorder": post, "steps": steps}


def tree_stats(root):
    def height(node):
        if node is None:
            return -1
        return 1 + max(height(node.left), height(node.right))

    def count(node):
        if node is None:
            return 0
        return 1 + count(node.left) + count(node.right)

    def is_full(node):
        """Every node has 0 or 2 children."""
        if node is None:
            return True
        if (node.left is None) != (node.right is None):
            return False
        return is_full(node.left) and is_full(node.right)

    def is_complete(root):
        """Every level is fully filled except possibly the last, which is
        filled left-to-right with no gaps. Checked via BFS: once a missing
        child is seen, every node processed afterward must also be missing —
        any real node appearing after a gap means it isn't pushed as far
        left as possible."""
        if root is None:
            return True
        queue = [root]
        seen_gap = False
        while queue:
            node = queue.pop(0)
            if node is None:
                seen_gap = True
            else:
                if seen_gap:
                    return False
                queue.append(node.left)
                queue.append(node.right)
        return True

    return {
        "height": height(root),
        "node_count": count(root),
        "is_full_binary_tree": is_full(root),
        "is_complete_binary_tree": is_complete(root),
    }
