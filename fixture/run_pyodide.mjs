// Run run_fixture.py inside Pyodide: npm i pyodide; node run_pyodide.mjs run_fixture.py inputs.tsv out.tsv
import { loadPyodide } from "pyodide";
import fs from "fs";
const [,, runner, inputs, out] = process.argv;
const py = await loadPyodide();
py.FS.writeFile("/run_fixture.py", fs.readFileSync(runner, "utf8"));
py.FS.writeFile("/inputs.tsv", fs.readFileSync(inputs, "utf8"));
await py.runPythonAsync(`
import sys, io, runpy, platform
buf = io.StringIO(); old = sys.stdout; sys.stdout = buf
sys.argv = ["run_fixture.py", "/inputs.tsv"]
try:
    runpy.run_path("/run_fixture.py", run_name="__main__")
finally:
    sys.stdout = old
open("/out.tsv","w").write(buf.getvalue())
print(sys.version, platform.platform(), file=sys.stderr)
`);
fs.writeFileSync(out, py.FS.readFile("/out.tsv", {encoding:"utf8"}));
