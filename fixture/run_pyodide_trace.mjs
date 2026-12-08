// Run prefix_trace.py inside Pyodide and copy the binary trace out: node run_pyodide_trace.mjs prefix_trace.py out.bin
import { loadPyodide } from "pyodide";
import fs from "fs";
const [,, script, out] = process.argv;
const py = await loadPyodide();
py.FS.writeFile("/prefix_trace.py", fs.readFileSync(script, "utf8"));
await py.runPythonAsync(`
import sys, runpy, platform
sys.argv = ["prefix_trace.py", "/trace.bin"]
runpy.run_path("/prefix_trace.py", run_name="__main__")
print(sys.version, platform.platform(), file=sys.stderr)
`);
fs.writeFileSync(out, py.FS.readFile("/trace.bin"));
