// A whole Word file for "Convert to LaTeX": ui.js loads this when a .docx is
// chosen. Pandoc reads the file in the browser (site/feedback/pandoc.js), and
// core.js converts what it read, as it does for pasted text.
//
//   readWord(bytes, progress)     -> {html, pictures: {name: Uint8Array}}
//   thesisZip(result, pictures)   -> the parts of a ZIP: result.files, and the
//                                    pictures their \includegraphics lines name
import { pandoc } from "../feedback/pandoc.js";
import { unzip, zip } from "../zip.js";

export async function readWord(bytes, progress) {
  // Taken out first: Pandoc's worker is not started for a file that is not a .docx.
  const media = await unzip(bytes, name => /^word\/media\//.test(name));
  const pictures = {};
  for (const name of Object.keys(media)) pictures[name.replace(/.*\//, "")] = media[name];
  const page = await pandoc({ from: "docx", to: "html", wrap: "none", "html-math-method": { method: "mathjax" },
                              "input-files": ["draft.docx"], "output-file": "draft.html" }, { "draft.docx": bytes }, progress);
  return { html: new TextDecoder().decode(page), pictures };
}

export function thesisZip(result, pictures) {
  const files = {};
  for (const file of result.files) files[file.path] = file.latex;
  for (const [, name] of result.files.map(file => file.latex).join("\n").matchAll(/^(?: {2}\\includegraphics\[.*?\]|% .*)\{?figures\/([\w.-]+)/gm)) {
    if (pictures[name]) files["figures/" + name] = pictures[name];
  }
  return zip(files);
}
