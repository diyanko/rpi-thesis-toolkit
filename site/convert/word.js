// A whole Word file for "Convert to LaTeX": ui.js loads this when a .docx is
// chosen. Pandoc reads the file in the browser (site/feedback/pandoc.js), and
// core.js converts what it read, as it does for pasted text.
//
//   readWord(bytes, progress)     -> {html, pictures: {name: Uint8Array}, comments: how many,
//                                    lost: [names of pictures that Pandoc skipped],
//                                    drawn: how many charts, diagrams, and drawings it skipped}
//   thesisZip(result, pictures)   -> the parts of a ZIP: result.files, the pictures
//                                    their \includegraphics lines name, and result.lost
import { pandoc } from "../feedback/pandoc.js";
import { replaceInZip, unzip, zip } from "../zip.js";

const DOCUMENT = "word/document.xml", COMMENTS = "word/comments.xml", LINKS = "word/_rels/document.xml.rels";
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

// The pictures the text shows that did not come through, such as those in a
// group of shapes: Pandoc skips the group without a word.
function lostPictures(xml, links, html) {
  const files = {};
  for (const [link] of links.matchAll(/<Relationship\b[^>]*>/g)) {
    files[(/\bId="([^"]*)"/.exec(link) || [])[1]] = ((/\bTarget="([^"]*)"/.exec(link) || [])[1] || "").replace(/.*\//, "");
  }
  const shown = xml.matchAll(/<(?:a:blip|v:imagedata)\b[^>]*?\br:(?:embed|id)="([^"]*)"/g);
  return [...new Set([...shown].map(([, id]) => files[id]))].filter(name => name && !html.includes("media/" + name));
}

// Charts, SmartArt, and drawings made of shapes hold no picture file.
function drawings(xml) {
  return [...xml.matchAll(/<w:drawing\b[^]*?<\/w:drawing>/g)].filter(([drawing]) =>
    /<a:graphicData\b[^>]*\buri="[^"]*\/(?:diagram|chart|chartex|wordprocessingGroup|wordprocessingCanvas)"/.test(drawing) && !/<a:blip\b/.test(drawing)).length;
}

export async function readWord(bytes, progress) {
  // Taken out first: Pandoc's worker is not started for a file that is not a .docx.
  const parts = await unzip(bytes, name => /^word\/media\//.test(name) || [DOCUMENT, COMMENTS, LINKS].includes(name));
  const text = name => new TextDecoder().decode(parts[name] || new Uint8Array()), xml = text(DOCUMENT);
  const pictures = {}, comments = (text(COMMENTS).match(/<w:comment\s/g) || []).length;
  for (const name of Object.keys(parts)) if (/^word\/media\//.test(name)) pictures[name.replace(/.*\//, "")] = parts[name];
  if (/<w:fldSimple\b/.test(xml)) bytes = new Uint8Array(await new Blob(replaceInZip(bytes, DOCUMENT, longFields(xml))).arrayBuffer());
  const page = await pandoc({ from: "docx", to: "html", wrap: "none", "html-math-method": { method: "mathjax" },
                              standalone: true, template: "page.html",
                              "input-files": ["draft.docx"], "output-file": "draft.html" },
                            { "draft.docx": bytes, "page.html": new TextEncoder().encode(PAGE) }, progress);
  const html = new TextDecoder().decode(page);
  const once = xml.replace(/<mc:Fallback>[^]*?<\/mc:Fallback>/g, "");   // the second copy for old versions
  return { html, pictures, comments, drawn: drawings(once), lost: lostPictures(once, text(LINKS), html).filter(name => pictures[name]) };
}

export function thesisZip(result, pictures) {
  const files = {};
  for (const file of result.files) files[file.path] = file.latex;
  for (const [, name] of result.files.map(file => file.latex).join("\n").matchAll(/^(?: {2}\\includegraphics\[.*?\]|% .*)\{?figures\/([\w.-]+)/gm)) {
    if (pictures[name]) files["figures/" + name] = pictures[name];
  }
  for (const name of result.lost) files["figures/" + name] = pictures[name];
  return zip(files);
}
