// Pandoc in the browser, for any page of the website:
//
//   const {pandoc} = await import(".../feedback/pandoc.js");
//   const bytes = await pandoc(options, files, progress);
//
// options are Pandoc's defaults-file settings (from, to, "input-files",
// "output-file", ...), files is {name: Uint8Array}, and progress(part) is
// called with 0 to 1 while Pandoc itself loads, the first time only. Runs in a
// worker (worker.js), one job at a time, and uploads nothing.
let worker = null;

export function pandoc(options, files, progress = () => {}) {
  if (!worker) worker = new Worker(new URL("worker.js", import.meta.url), {type: "module"});
  return new Promise((resolve, reject) => {
    function stop(message) {
      worker.terminate();
      worker = null;
      reject(new Error(message));
    }
    worker.onmessage = ({data}) => {
      if (data.progress !== undefined) progress(data.progress);
      else if (data.error) stop(data.error);
      else resolve(data.output);
    };
    worker.onerror = () => stop("import");
    worker.postMessage({options, files});
  });
}
