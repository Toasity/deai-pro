import gc
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path


class Session:
    """Runs pipelines one after another in this Python process"""

    def __init__(self):
        self.cache = {}  # later: results shared between pipelines (feature cache)

    def run(self, tree, path):
        """Run the code of one pipeline and return its printed lines"""
        path = Path(path)
        namespace = {"__name__": "__main__", "__file__": str(path)}

        output = io.StringIO()
        old_sys_path = sys.path.copy()
        sys.path.insert(0, str(path.resolve().parent))  # so "import settings" works
        with redirect_stdout(output):
            exec(compile(tree, str(path), "exec"), namespace)
        sys.path[:] = old_sys_path
        namespace.clear()  # free the data of this pipeline before the next one
        gc.collect()
        return output.getvalue().splitlines(keepends=True)
