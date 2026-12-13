-- Daily totals by download type and toolkit version. Version is '' when unknown.
CREATE TABLE IF NOT EXISTS downloads (
  day TEXT NOT NULL,
  asset TEXT NOT NULL CHECK (asset IN ('starter', 'overleaf', 'class', 'cheatsheet')),
  version TEXT NOT NULL DEFAULT '' CHECK (version = '' OR version GLOB '[0-9]*.[0-9]*.[0-9]*'),
  total INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, asset, version)
);
-- Totals from before versions were counted (until the Worker above was deployed); kept, no longer written.
CREATE TABLE IF NOT EXISTS daily_downloads (
  day TEXT NOT NULL,
  asset TEXT NOT NULL CHECK (asset IN ('starter', 'overleaf', 'class', 'cheatsheet')),
  total INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, asset)
);
