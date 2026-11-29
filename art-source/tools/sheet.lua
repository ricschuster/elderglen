-- Packs pictures into one indexed sprite, one frame per picture, for export_sheets.py.
-- Run headless only: aseprite -b --script-param ... --script sheet.lua
-- Params: sources and names (';' separated, same order), gpl (the shared palette),
-- cell ("WxH", or "auto": the largest picture rounded up to 16), out (.aseprite to write).
-- Each picture sits bottom centre in its cell (note 115), so anchors match. A source must
-- be indexed on the shared palette with transparent index 0; layers are flattened (visible
-- layers only), so a layered .aseprite exports the same way as a PNG.

local function split(s)
  local t = {}
  for part in string.gmatch(s, "[^;]+") do table.insert(t, part) end
  return t
end

local sources, names = split(app.params.sources), split(app.params.names)
local pal = Palette{ fromFile = app.params.gpl }

local function same(a, b)
  return a.red == b.red and a.green == b.green and a.blue == b.blue
end

local pics, cw, ch = {}, 0, 0
for i, path in ipairs(sources) do
  local s = app.open(path)
  if not s then error(path .. ": cannot open") end
  if s.colorMode ~= ColorMode.INDEXED then error(path .. ": not indexed") end
  if s.transparentColor ~= 0 then error(path .. ": transparent index is not 0") end
  if #s.frames ~= 1 then error(path .. ": has " .. #s.frames .. " frames; one expected") end
  local sp = s.palettes[1]
  for k = 1, #pal - 1 do
    -- an older file's missing entries are black padding; the sheet gets the full palette
    if k < #sp then
      local c = sp:getColor(k)
      if not same(c, pal:getColor(k)) and not (c.red == 0 and c.green == 0 and c.blue == 0) then
        error(path .. ": palette drift at index " .. k)
      end
    end
  end
  s:flatten()
  local cel = s.layers[1]:cel(1)
  table.insert(pics, {
    name = names[i], w = s.width, h = s.height,
    image = cel and Image(cel.image) or nil, pos = cel and cel.position or Point(0, 0),
  })
  cw, ch = math.max(cw, s.width), math.max(ch, s.height)
  s:close()
end

if app.params.cell == "auto" then
  cw, ch = math.ceil(cw / 16) * 16, math.ceil(ch / 16) * 16
else
  local w, h = string.match(app.params.cell, "(%d+)x(%d+)")
  cw, ch = tonumber(w), tonumber(h)
end

local out = Sprite(cw, ch, ColorMode.INDEXED)
out:setPalette(pal)
out.transparentColor = 0
local layer = out.layers[1]
layer.name = "pictures"
for i, p in ipairs(pics) do
  if p.w > cw or p.h > ch then error(p.name .. " is larger than the cell") end
  if i > 1 then out:newEmptyFrame(i) end
  local img = Image(cw, ch, ColorMode.INDEXED)
  if p.image then
    local ox, oy = (cw - p.w) // 2, ch - p.h
    img:drawImage(p.image, Point(ox + p.pos.x, oy + p.pos.y))
  end
  out:newCel(layer, i, img, Point(0, 0))
  local tag = out:newTag(i, i)
  tag.name = p.name
end
out:saveAs(app.params.out)
print(string.format("packed %d pictures into %dx%d cells", #pics, cw, ch))
