import ast, sys, os

def build_call_graph(node, callers):
    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.FunctionDef):
            callers[child.name] = set()
            # look for calls inside this function
            for sub in ast.walk(child):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name):
                    callers[child.name].add(sub.func.id)
        build_call_graph(child, callers)

def max_depth(call_graph):
    memo = {}
    def dfs(func):
        if func not in call_graph:
            return 1
        if func in memo:
            return memo[func]
        depth = 1 + max((dfs(c) for c in call_graph[func] if c != func), default=0)
        memo[func] = depth
        return depth
    return max((dfs(f) for f in call_graph), default=0)

def analyze(path):
    if not os.path.isfile(path):
        print(f"File not found: {path}")
        return
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()
    tree = ast.parse(source)
    callers = {}
    build_call_graph(tree, callers)
    depth = max_depth(callers)
    print(f"Maximum function call depth in '{os.path.basename(path)}': {depth}")

if __name__ == "__main__":
    if len(sys.argv) >= 2:
        analyze(sys.argv[1])
    else:
        print("Usage: python layer_depth_analyzer <python_file.py>")