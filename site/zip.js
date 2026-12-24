/* ZIP files in the browser, for any page of the website:
     replaceInZip(bytes, name, text)  the starter ZIP with metadata.tex filled in
     await unzip(bytes, wanted)       {name: Uint8Array}; wanted(name) picks entries
     zip(files)                       a new ZIP of {name: string or Uint8Array}
   scripts/tests/test_settings.py and test_convert.py open the results. */
const LOCAL = 0x04034b50, CENTRAL = 0x02014b50, END = 0x06054b50;

function crc32(bytes) {
  let crc = -1;
  for (const byte of bytes) {
    crc ^= byte;
    for (let bit = 0; bit < 8; bit++) crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0);
  }
  return ~crc >>> 0;
}

// Where the list of entries starts, and how many there are.
function directoryOf(bytes, view) {
  let end = bytes.length - 22;
  while (end >= 0 && view.getUint32(end, true) !== END) end--;
  if (end < 0) throw new Error("not a ZIP");
  return {end, at: view.getUint32(end + 16, true), count: view.getUint16(end + 10, true)};
}

export async function unzip(bytes, wanted = () => true) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength), files = {};
  let {at, count} = directoryOf(bytes, view);
  for (; count > 0; count--) {
    if (view.getUint32(at, true) !== CENTRAL) throw new Error("damaged ZIP");
    const nameLength = view.getUint16(at + 28, true), from = view.getUint32(at + 42, true);
    const name = new TextDecoder().decode(bytes.subarray(at + 46, at + 46 + nameLength));
    if (!name.endsWith("/") && wanted(name)) {
      const start = from + 30 + view.getUint16(from + 26, true) + view.getUint16(from + 28, true);
      const content = bytes.subarray(start, start + view.getUint32(at + 20, true));
      files[name] = view.getUint16(at + 10, true) === 0 ? content : new Uint8Array(await new Response(
        new Blob([content]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).arrayBuffer());
    }
    at += 46 + nameLength + view.getUint16(at + 30, true) + view.getUint16(at + 32, true);
  }
  return files;
}

// Entries are stored, not compressed. Returns the parts of the ZIP, for a Blob.
export function zip(files) {
  const body = [], directory = [];
  let offset = 0, size = 0;
  for (const [path, content] of Object.entries(files)) {
    const name = new TextEncoder().encode(path), data = typeof content === "string" ? new TextEncoder().encode(content) : content;
    const local = new Uint8Array(30 + name.length), entry = new Uint8Array(46 + name.length);
    for (const [part, mark, base] of [[local, LOCAL, 4], [entry, CENTRAL, 6]]) {
      const view = new DataView(part.buffer);
      view.setUint32(0, mark, true);
      view.setUint16(4, 20, true);
      view.setUint16(base, 20, true);
      view.setUint16(base + 2, 0x800, true);     // names are UTF-8
      view.setUint16(base + 8, 0x21, true);      // the date a ZIP starts counting from: 1980-01-01
      view.setUint32(base + 10, crc32(data), true);
      view.setUint32(base + 14, data.length, true);
      view.setUint32(base + 18, data.length, true);
      view.setUint16(base + 22, name.length, true);
      part.set(name, part.length - name.length);
    }
    new DataView(entry.buffer).setUint32(42, offset, true);
    body.push(local, data);
    directory.push(entry);
    offset += local.length + data.length;
    size += entry.length;
  }
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, END, true);
  end.setUint16(8, directory.length, true);
  end.setUint16(10, directory.length, true);
  end.setUint32(12, size, true);
  end.setUint32(16, offset, true);
  return [...body, ...directory, new Uint8Array(end.buffer)];
}

// bytes: a ZIP as a Uint8Array. Returns the parts of the new ZIP, for a Blob.
export function replaceInZip(bytes, name, text) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let {end, at, count} = directoryOf(bytes, view);
  const data = new TextEncoder().encode(text), body = [], directory = [];
  let offset = 0, replaced = false;
  for (; count > 0; count--) {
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
