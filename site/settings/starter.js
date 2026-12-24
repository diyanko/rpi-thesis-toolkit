/* The starter ZIP with one file changed: metadata.tex, filled in from the form.
   Every other entry is copied as it is, so nothing is unpacked here. No browser
   APIs beyond typed arrays; scripts/tests/test_settings.py opens the result. */
const LOCAL = 0x04034b50, CENTRAL = 0x02014b50, END = 0x06054b50;

function crc32(bytes) {
  let crc = -1;
  for (const byte of bytes) {
    crc ^= byte;
    for (let bit = 0; bit < 8; bit++) crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0);
  }
  return ~crc >>> 0;
}

// bytes: a ZIP as a Uint8Array. Returns the parts of the new ZIP, for a Blob.
export function replaceInZip(bytes, name, text) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let end = bytes.length - 22;
  while (end >= 0 && view.getUint32(end, true) !== END) end--;
  if (end < 0) throw new Error("not a ZIP");
  const data = new TextEncoder().encode(text), body = [], directory = [];
  let at = view.getUint32(end + 16, true), offset = 0, replaced = false;
  for (let left = view.getUint16(end + 10, true); left > 0; left--) {
    if (view.getUint32(at, true) !== CENTRAL) throw new Error("damaged ZIP");
    const nameLength = view.getUint16(at + 28, true);
    const next = at + 46 + nameLength + view.getUint16(at + 30, true) + view.getUint16(at + 32, true);
    const entry = bytes.slice(at, next), entryView = new DataView(entry.buffer);
    const from = view.getUint32(at + 42, true);
    if (view.getUint32(from, true) !== LOCAL) throw new Error("damaged ZIP");
    const start = from + 30 + view.getUint16(from + 26, true) + view.getUint16(from + 28, true);
    const head = bytes.slice(from, start), headView = new DataView(head.buffer);
    let content = bytes.subarray(start, start + view.getUint32(at + 20, true));
    if (new TextDecoder().decode(entry.subarray(46, 46 + nameLength)) === name) {
      // Stored as it is (method 0): new checksum and sizes in both headers.
      content = data;
      replaced = true;
      for (const [header, base] of [[headView, 6], [entryView, 8]]) {
        header.setUint16(base + 2, 0, true);
        header.setUint32(base + 8, crc32(data), true);
        header.setUint32(base + 12, data.length, true);
        header.setUint32(base + 16, data.length, true);
      }
    }
    entryView.setUint32(42, offset, true);
    body.push(head, content);
    directory.push(entry);
    offset += head.length + content.length;
    at = next;
  }
  if (!replaced) throw new Error("no " + name + " in the ZIP");
  const tail = bytes.slice(end), tailView = new DataView(tail.buffer);
  tailView.setUint32(12, directory.reduce((sum, entry) => sum + entry.length, 0), true);
  tailView.setUint32(16, offset, true);
  return [...body, ...directory, tail];
}
