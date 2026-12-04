function CodeBlock(el)
  local path = el.attributes.include
  if not path then return nil end
  local f = io.open(path, "r")
  if not f then error("include-code: cannot open " .. path) end
  el.text = f:read("a"):gsub("%s+$", "")
  f:close()
  el.attributes.include = nil
  return el
end
