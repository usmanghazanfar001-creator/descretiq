GUIDES = {}

GUIDES["graph-theory"] = {
 "intro": [
  "A graph is a set of vertices joined by edges. That simple structure models road maps, social networks, task dependencies, circuits and molecules. Graph theory asks about degrees, paths, cycles, connectivity and colourings.",
  "Several of its best results are checkable conditions: you can decide whether a route that uses every edge exists just by counting degrees, without searching.",
 ],
 "concepts": [
  ("Basic vocabulary and the handshaking lemma", "A simple graph has no loops or repeated edges. The degree of a vertex is the number of edges at it. Each edge contributes to two degrees, so `Σ deg(v) = 2|E|`. Consequently the number of odd-degree vertices is always even."),
  ("Euler and Hamiltonian routes", "An Euler circuit uses every edge exactly once and returns to the start; it exists in a connected graph exactly when every vertex has even degree. An Euler path exists exactly when there are 0 or 2 odd vertices. A Hamiltonian cycle visits every vertex once; there is no simple test for it, although Dirac's theorem gives a sufficient condition (n ≥ 3 and every degree at least n/2)."),
  ("Bipartite graphs and colouring", "A graph is bipartite exactly when it has no odd cycle, which is the same as being 2-colourable. The chromatic number is the fewest colours needed so that adjacent vertices differ. For a connected planar graph, Euler's formula says v − e + f = 2."),
  ("Standard families", "The complete graph Kₙ has n(n − 1)/2 edges. The complete bipartite graph K_{m,n} has m·n edges. A cycle Cₙ has n edges, and a path on n vertices has n − 1."),
 ],
 "examples": [
  {"title": "The Königsberg bridges",
   "problem": "Four land masses are joined by seven bridges, with degrees 3, 3, 3 and 5. Can you cross every bridge exactly once?",
   "steps": ["Degree sum: 3 + 3 + 3 + 5 = 14 = 2 × 7, which matches the seven bridges.", "All four vertices have odd degree, but an Euler path allows at most two."],
   "answer": "No such walk exists. This is the problem that started graph theory."},
  {"title": "Reading properties from a small graph",
   "problem": "Vertices A, B, C, D with edges AB, BC, CD, DA, AC.",
   "steps": ["Degrees: A = 3, B = 2, C = 3, D = 2, summing to 10 = 2 × 5.", "Exactly two odd vertices (A and C), so an Euler path exists but an Euler circuit does not. One such path is A–B–C–D–A–C.",
             "A, B, C form a triangle, which is an odd cycle, so the graph is not bipartite."],
   "answer": "It has an Euler path from A to C, no Euler circuit, and is not bipartite."},
 ],
 "mistakes": [
  "Confusing Euler (every edge once) with Hamiltonian (every vertex once).",
  "Forgetting that a loop adds 2 to a vertex's degree, or forgetting to halve the degree sum when counting edges.",
  "Thinking “connected” means every vertex is adjacent to every other. That is a complete graph.",
  "Calling a graph bipartite because it looks two-sided, without checking for odd cycles.",
 ],
 "applications": [
  "Routing, GPS and social-network analysis all treat their data as graphs.",
  "Graph colouring schedules exams without clashes and allocates registers in compilers.",
  "Dependency graphs order tasks in build systems; molecular graphs model chemistry.",
 ],
 "practice": [
  ("How many edges does K₇ have?", "7·6/2 = 21."),
  ("Can a graph have exactly three vertices of odd degree?", "No. By the handshaking lemma the number of odd-degree vertices is even."),
  ("Does K₅ have an Euler circuit? Does K₄?", "K₅ does, because every degree is 4. K₄ does not, because every degree is 3."),
 ],
}

GUIDES["graph-algorithms"] = {
 "intro": [
  "Graph algorithms each answer a specific question: what can I reach, what is the shortest route, in what order should tasks run. Breadth-first and depth-first search explore a graph; Dijkstra, Bellman–Ford and Floyd–Warshall find shortest paths; topological sort orders a dependency graph.",
  "Choosing the right one depends on three things: are edges weighted, can weights be negative, and is the graph directed and acyclic?",
 ],
 "concepts": [
  ("BFS and DFS", "BFS explores in layers using a queue and finds the fewest-edge path in an unweighted graph. DFS dives as deep as possible using a stack or recursion and is the basis for cycle detection, connected components and topological sort. Both run in O(V + E) on an adjacency list."),
  ("Dijkstra's algorithm", "Repeatedly settle the unsettled vertex with the smallest known distance and relax its outgoing edges. It requires non-negative weights and runs in O((V + E) log V) with a heap. A negative edge breaks it because a vertex already settled could later be improved."),
  ("Bellman–Ford and Floyd–Warshall", "Bellman–Ford relaxes every edge V − 1 times, tolerates negative weights, and detects a negative cycle if a further pass still improves something; it runs in O(VE). Floyd–Warshall computes all-pairs shortest paths by dynamic programming over allowed intermediate vertices in O(V³)."),
  ("Topological sort", "A topological order lists vertices so every edge points forward. It exists exactly when the directed graph has no cycle, and it can be built with DFS finishing times or Kahn's algorithm, which repeatedly removes vertices with no incoming edges."),
 ],
 "examples": [
  {"title": "Dijkstra by hand",
   "problem": "Undirected graph: A–B 4, A–C 2, C–B 1, B–D 5, C–D 8, D–E 3. Shortest distances from A?",
   "steps": ["Settle A (0): B = 4, C = 2.", "Settle C (2): B improves to 3, D = 10.", "Settle B (3): D improves to 8.", "Settle D (8): E = 11."],
   "answer": "A = 0, C = 2, B = 3, D = 8, E = 11. The route to E is A–C–B–D–E."},
  {"title": "Topological orders",
   "problem": "Tasks with dependencies A→B, A→C, B→D, C→D. List the valid orders.",
   "steps": ["A has no prerequisites, so it comes first; D depends on both B and C, so it comes last.", "B and C can appear in either order."],
   "answer": "A, B, C, D and A, C, B, D. Adding an edge D→A would create a cycle and no order would exist."},
 ],
 "mistakes": [
  "Running Dijkstra on a graph with negative edge weights.",
  "Using BFS for weighted shortest paths. It only minimises the number of edges.",
  "Forgetting to mark vertices as visited, which causes infinite loops on cycles.",
  "Expecting a unique traversal order. BFS and DFS orders depend on how neighbours are listed.",
  "Confusing a single negative edge (fine for Bellman–Ford) with a negative cycle (no shortest path exists).",
 ],
 "applications": [
  "Link-state routing (OSPF) uses Dijkstra, and distance-vector routing (RIP) is built on Bellman–Ford.",
  "Build tools and course-prerequisite planners use topological sort.",
  "BFS measures degrees of separation in social networks; Floyd–Warshall suits all-pairs queries on small networks.",
 ],
 "practice": [
  ("What is the time complexity of BFS on an adjacency-list graph?", "O(V + E)."),
  ("Why can Dijkstra fail when an edge is negative?", "It assumes a settled vertex can never be improved, but a later negative edge can shorten a path to it."),
  ("Does a directed graph containing a cycle have a topological order?", "No."),
 ],
}

GUIDES["trees"] = {
 "intro": [
  "A tree is a connected graph with no cycles. Trees describe file systems, HTML documents, organisation charts, parse trees and decision processes, and special trees such as binary search trees make searching fast.",
  "Several different-looking conditions turn out to be equivalent ways of saying “this is a tree”, and rooted binary trees add traversal orders that show up constantly in programming.",
 ],
 "concepts": [
  ("Equivalent definitions", "For a graph with n vertices, these are equivalent: connected and acyclic; connected with n − 1 edges; acyclic with n − 1 edges; exactly one simple path between any two vertices. Every tree with at least two vertices has at least two leaves."),
  ("Rooted and binary trees", "A rooted tree has a root, parents, children, leaves and internal vertices. In a binary tree every node has at most two children. A full binary tree with i internal nodes has i + 1 leaves, and a binary tree of height h has at most 2^(h+1) − 1 nodes."),
  ("Traversals", "Preorder visits root, left, right. Inorder visits left, root, right. Postorder visits left, right, root. Level-order visits row by row (BFS). Inorder on a binary search tree returns the keys in sorted order."),
  ("Spanning trees and search trees", "A spanning tree of a connected graph keeps all vertices using n − 1 edges; Kruskal's and Prim's algorithms find one of minimum total weight. In a binary search tree, left keys are smaller and right keys larger, so searching takes time proportional to the height, between log n and n."),
 ],
 "examples": [
  {"title": "All four traversals of one tree",
   "problem": "A is the root with children B and C. B has children D and E. C has only a right child F.",
   "steps": ["Preorder (root first): A, B, D, E, C, F.", "Inorder: left subtree of A gives D, B, E; then A; then C's subtree gives C, F.",
             "Postorder (root last): D, E, B, F, C, A.", "Level-order: A | B, C | D, E, F."],
   "answer": "Preorder ABDECF, inorder DBEACF, postorder DEBFCA, level-order ABCDEF."},
  {"title": "Is it a tree?",
   "problem": "Five vertices with edges AB, BC, CD, DE. Then add AE.",
   "steps": ["Four edges on five vertices, and the graph is connected: it is a tree (a path).", "Adding AE gives five edges and creates the cycle A–B–C–D–E–A."],
   "answer": "The first graph is a tree; the second is not, since it has a cycle."},
 ],
 "mistakes": [
  "Thinking n − 1 edges alone proves a tree. The graph must also be connected (or acyclic).",
  "Mixing up traversal orders. In preorder the root is first; in postorder it is last.",
  "Assuming a binary search tree is balanced. Inserting sorted keys produces a chain of height n − 1.",
  "Mixing up height, depth and number of levels, which differ by conventions. State yours.",
 ],
 "applications": [
  "File systems and database indexes (B-trees) are trees.",
  "Compilers build abstract syntax trees, and postorder traversal evaluates expression trees.",
  "Decision trees, game trees and Huffman coding trees are used in machine learning, AI and compression.",
 ],
 "practice": [
  ("How many edges does a tree with 12 vertices have?", "11."),
  ("A full binary tree has 10 internal nodes. How many leaves and nodes in total?", "11 leaves and 21 nodes."),
  ("Which traversal of a binary search tree visits keys in sorted order?", "Inorder."),
 ],
}

GUIDES["matrices"] = {
 "intro": [
  "A matrix is a rectangular array of numbers. In discrete mathematics matrices record relations and graphs (0–1 and adjacency matrices), represent transformations, and encode systems of linear equations.",
  "The key operations are addition, multiplication, transpose, determinant and inverse. Multiplication is the one that behaves differently from ordinary arithmetic, and it is where most mistakes occur.",
 ],
 "concepts": [
  ("Dimensions and addition", "An m × n matrix has m rows and n columns. Addition and subtraction need identical dimensions and work entry by entry; scalar multiplication scales every entry."),
  ("Matrix multiplication", "An m × n matrix times an n × p matrix is m × p, with `(AB)ᵢⱼ = Σₖ aᵢₖ·bₖⱼ`. The inner dimensions must match. Multiplication is associative but generally not commutative."),
  ("Special matrices and the transpose", "The identity I satisfies AI = IA = A. A matrix is symmetric when A = Aᵀ. The transpose reverses products: `(AB)ᵀ = BᵀAᵀ`."),
  ("Determinant, inverse and walks in graphs", "For a 2 × 2 matrix the determinant is ad − bc, and the inverse exists exactly when it is non-zero. Entry (i, j) of Aᵏ, for an adjacency matrix A, counts the walks of length k from vertex i to vertex j."),
 ],
 "examples": [
  {"title": "Multiplication order, determinant and inverse",
   "problem": "A = [[1, 2], [3, 4]] and B = [[0, 1], [1, 0]]. Find AB, BA, det A and A⁻¹.",
   "steps": ["AB = [[1·0 + 2·1, 1·1 + 2·0], [3·0 + 4·1, 3·1 + 4·0]] = [[2, 1], [4, 3]].", "BA = [[3, 4], [1, 2]], which differs from AB.",
             "det A = 1·4 − 2·3 = −2.", "A⁻¹ = (1/−2)·[[4, −2], [−3, 1]] = [[−2, 1], [1.5, −0.5]]."],
   "answer": "AB ≠ BA, det A = −2, and A⁻¹ = [[−2, 1], [1.5, −0.5]]."},
  {"title": "Counting walks with a power of the adjacency matrix",
   "problem": "Path graph A–B–C has adjacency matrix M = [[0,1,0],[1,0,1],[0,1,0]]. Interpret M².",
   "steps": ["M² = [[1,0,1],[0,2,0],[1,0,1]].", "Entry (A, C) = 1: the only length-2 walk from A to C is A–B–C.", "Entry (B, B) = 2: B–A–B and B–C–B."],
   "answer": "M² counts length-2 walks between every pair of vertices."},
 ],
 "mistakes": [
  "Assuming AB = BA.",
  "Multiplying matrices whose inner dimensions do not match.",
  "Multiplying entry by entry instead of row by column.",
  "Trying to invert a matrix with determinant 0.",
  "Writing (AB)⁻¹ = A⁻¹B⁻¹. The correct order is B⁻¹A⁻¹.",
 ],
 "applications": [
  "Boolean matrix powers compute transitive closure and reachability.",
  "Computer graphics uses matrices for rotation and scaling, and machine learning stores weights as matrices.",
  "Markov chains describe state changes with transition matrices.",
 ],
 "practice": [
  ("Can a 2 × 3 matrix be multiplied by another 2 × 3 matrix?", "No. The inner dimensions (3 and 2) do not match."),
  ("What does det A = 0 tell you?", "A is singular: it has no inverse, and its rows are linearly dependent."),
  ("What is the transpose of [[1, 2], [3, 4]]?", "[[1, 3], [2, 4]]."),
 ],
}
