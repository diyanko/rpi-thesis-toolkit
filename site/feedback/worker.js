// Runs Pandoc (its own WebAssembly build, pandoc.wasm) in a worker, so the
// page stays usable while a Word copy is made (site/feedback/copy.js). Only
// this site's files are loaded, and the thesis text never leaves the browser.
//
// In:  {options, files: {name: Uint8Array}}    Pandoc's own option names
// Out: {progress: 0..1} while Pandoc arrives, then {output, warnings} or {error}
//
// The calls below follow pandoc-wasm's core.js (MIT license; see
// docs/project/attribution.md). pandoc/ holds browser_wasi_shim, unchanged.
import { ConsoleStdout, File, OpenFile, PreopenDirectory, WASI } from "./pandoc/index.js";

let ready = null;

// pandoc.wasm.gz: about 17 MB to load, 62 MB unpacked. The browser keeps it.
async function load() {
  const reply = await fetch(new URL("pandoc/pandoc.wasm.gz", import.meta.url));
  if (!reply.ok) throw new Error("pandoc " + reply.status);
  const total = Number(reply.headers.get("content-length")) || 17e6;
  let got = 0;
  const counted = reply.body.pipeThrough(new TransformStream({
    transform(chunk, out) { got += chunk.length; postMessage({ progress: Math.min(1, got / total) }); out.enqueue(chunk); }
  }));
  // A server may already have unpacked it (Content-Encoding: gzip).
  const [peek, rest] = counted.tee();
  const reader = peek.getReader(), first = (await reader.read()).value || new Uint8Array();
  reader.cancel();
  const packed = first[0] === 0x1f && first[1] === 0x8b;
  const bytes = await new Response(packed ? rest.pipeThrough(new DecompressionStream("gzip")) : rest).arrayBuffer();

  const root = new Map();
  const wasi = new WASI(["pandoc.wasm", "+RTS", "-H64m", "-RTS"], [], [
    new OpenFile(new File(new Uint8Array(), { readonly: true })),
    ConsoleStdout.lineBuffered(() => {}), ConsoleStdout.lineBuffered(() => {}),
    new PreopenDirectory("/", root)
  ], { debug: false });
  const { instance } = await WebAssembly.instantiate(bytes, { wasi_snapshot_preview1: wasi.wasiImport });
  const api = instance.exports, view = () => new DataView(api.memory.buffer);
  wasi.initialize(instance);
  api.__wasm_call_ctors();
  const text = value => {
    const data = new TextEncoder().encode(value), at = api.malloc(data.length + 1);
    new Uint8Array(api.memory.buffer).set(data, at);
    view().setUint8(at + data.length, 0);
    return [at, data.length];
  };
  const args = ["pandoc.wasm", "+RTS", "-H64m", "-RTS"], argc = api.malloc(4), argv = api.malloc(20), argvAt = api.malloc(4);
  args.forEach((arg, k) => { const [at] = text(arg); view().setUint32(argv + 4 * k, at, true); });
  view().setUint32(argc, args.length, true);
  view().setUint32(argv + 16, 0, true);
  view().setUint32(argvAt, argv, true);
  api.hs_init_with_rtsopts(argc, argvAt);
  return { api, root, text };
}

onmessage = async event => {
  const { options, files } = event.data;
  try {
    ready = ready || load();
    const { api, root, text } = await ready;
    const made = {};
    root.clear();
    root.set("stdin", new File(new Uint8Array(), { readonly: true }));
    for (const name of ["stdout", "stderr", "warnings", options["output-file"]]) {
      root.set(name, made[name] = new File(new Uint8Array(), { readonly: false }));
    }
    for (const name of Object.keys(files)) root.set(name, new File(files[name], { readonly: true }));
    api.convert(...text(JSON.stringify(options)));
    const read = name => new TextDecoder().decode(made[name].data);
    const output = made[options["output-file"]].data;
    if (!output.length) throw new Error(read("stderr") || "Pandoc made no file");
    postMessage({ output, warnings: read("warnings") });
  } catch (error) {
    ready = null;
    postMessage({ error: String(error && error.message || error) });
  }
};
