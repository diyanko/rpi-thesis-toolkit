// A whole Word file for "Convert to LaTeX": ui.js loads this when a .docx is
// chosen. Pandoc reads the file in the browser (site/feedback/pandoc.js), and
// core.js converts what it read, as it does for pasted text.
//
//   readWord(bytes, progress)     -> {html, pictures: {name: Uint8Array}, comments: how many}
//   thesisZip(result, pictures)   -> the parts of a ZIP: result.files, and the
//                                    pictures their \includegraphics lines name
import { pandoc } from "../feedback/pandoc.js";
import { replaceInZip, unzip, zip } from "../zip.js";

const DOCUMENT = "word/document.xml", COMMENTS = "word/comments.xml";
// The title, author, and abstract in Word's own styles, which Pandoc keeps apart from the text.
const PAGE = "$for(title)$<p>$title$</p>\n$endfor$$for(subtitle)$<p>$subtitle$</p>\n$endfor$$for(author)$<p>$author$</p>\n$endfor$" +
  "$for(date)$<p>$date$</p>\n$endfor$$if(abstract)$<h1>ABSTRACT</h1>\n$abstract$\n$endif$$body$\n";

// Word's Insert Caption writes the number of "Figure 1" as a short field, which
// Pandoc leaves out of a caption: the same field, written the long way.
export function longFields(xml) {
  const part = type => `<w:r><w:fldChar w:fldCharType="${type}"/></w:r>`;
  return xml.replace(/<w:fldSimple\b(?:"[^"]*"|[^">])*\/>/g, "").replace(/<w:fldSimple\b((?:"[^"]*"|[^">])*)>/g, (_, attributes) =>
    `${part("begin")}<w:r><w:instrText xml:space="preserve">${(/\bw:instr="([^"]*)"/.exec(attributes) || ["", ""])[1]}</w:instrText></w:r>${part("separate")}`)
    .replace(/<\/w:fldSimple>/g, part("end"));
}

export async function readWord(bytes, progress) {
  // Taken out first: Pandoc's worker is not started for a file that is not a .docx.
  const parts = await unzip(bytes, name => /^word\/media\//.test(name) || name === DOCUMENT || name === COMMENTS);
  const text = name => new TextDecoder().decode(parts[name] || new Uint8Array()), xml = text(DOCUMENT);
  const pictures = {}, comments = (text(COMMENTS).match(/<w:comment\s/g) || []).length;
  for (const name of Object.keys(parts)) if (/media/.test(name)) pictures[name.replace(/.*\//, "")] = parts[name];
  if (/<w:fldSimple\b/.test(xml)) bytes = new Uint8Array(await new Blob(replaceInZip(bytes, DOCUMENT, longFields(xml))).arrayBuffer());
  const page = await pandoc({ from: "docx", to: "html", wrap: "none", "html-math-method": { method: "mathjax" },
                              standalone: true, template: "page.html",
                              "input-files": ["draft.docx"], "output-file": "draft.html" },
                            { "draft.docx": bytes, "page.html": new TextEncoder().encode(PAGE) }, progress);
  return { html: new TextDecoder().decode(page), pictures, comments };
}

export function thesisZip(result, pictures) {
  const files = {};
  for (const file of result.files) files[file.path] = file.latex;
  for (const [, name] of result.files.map(file => file.latex).join("\n").matchAll(/^(?: {2}\\includegraphics\[.*?\]|% .*)\{?figures\/([\w.-]+)/gm)) {
    if (pictures[name]) files["figures/" + name] = pictures[name];
  }
  return zip(files);
}
