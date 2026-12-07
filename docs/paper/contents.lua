-- Emit an updateable Word TOC with a visible, pre-paginated field result.
local function escape(text)
  return (text:gsub('&', '&amp;'):gsub('<', '&lt;'):gsub('>', '&gt;'))
end

function Pandoc(doc)
  if FORMAT ~= 'docx' then return end

  local pages = {}
  local file = io.open('contents-pages.tsv', 'r')
  if file then
    for line in file:lines() do
      local title, page = line:match('^(.-)\t(%d+)$')
      if title then pages[title] = page end
    end
    file:close()
  end

  local entries = {}
  doc:walk({Header = function(heading)
    if heading.level <= 3 then
      local title = pandoc.utils.stringify(heading.content)
      table.insert(entries, {level = heading.level, title = title})
    end
  end})

  local xml = {}
  for i, entry in ipairs(entries) do
    local style = '<w:p><w:pPr><w:pStyle w:val="TOC' .. entry.level .. '"/></w:pPr>'
    local open = i == 1 and [[<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \o "1-3" \h \z </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>]] or ''
    local close = i == #entries and '<w:r><w:fldChar w:fldCharType="end"/></w:r>' or ''
    local page = pages[entry.title] or '?'
    if page == '?' and file then
      io.stderr:write('No cached TOC page for: ' .. entry.title .. '\n')
    end
    local result = '<w:r><w:t>' .. escape(entry.title) .. '</w:t></w:r><w:r><w:tab/></w:r><w:r><w:t>' .. page .. '</w:t></w:r>'
    table.insert(xml, style .. open .. result .. close .. '</w:p>')
  end

  return doc:walk({Div = function(div)
    if div.identifier == 'paper-contents' then
      return pandoc.RawBlock('openxml', table.concat(xml))
    end
  end})
end
