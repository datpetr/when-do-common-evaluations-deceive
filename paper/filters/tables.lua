-- Turns pandoc tables into booktabs `table` / `table*` floats: longtable cannot be used in two-column mode.
-- A table whose caption carries the class `wide` ({.wide}) spans both columns; {#tbl:name} gives it a label.

local function render(blocks)
  local s = pandoc.write(pandoc.Pandoc(blocks), 'latex')
  s = s:gsub('^%s+', ''):gsub('%s+$', ''):gsub('\n+', ' ')
  return s
end

local function is_numeric(text)
  return text ~= '' and text:match('^[%+%-%d%.,%%%(%)%s/x×−–]+$') ~= nil
end

function Table(tbl)
  local ncol = #tbl.colspecs
  local wide = tbl.attr.classes:includes('wide')

  -- rows
  local head_rows, body_rows = {}, {}
  for _, row in ipairs(tbl.head.rows) do table.insert(head_rows, row) end
  for _, body in ipairs(tbl.bodies) do
    for _, row in ipairs(body.body) do table.insert(body_rows, row) end
  end

  -- a body row with only its first cell filled heads a panel (subtable)
  local function is_panel(row)
    for i, cell in ipairs(row.cells) do
      local empty = pandoc.utils.stringify(cell.contents) == ''
      if (i == 1) == empty then return false end
    end
    return true
  end

  -- column specification: paragraph columns when pandoc found long cells, otherwise l / r by content
  local has_width, total = false, 0
  for _, spec in ipairs(tbl.colspecs) do
    if spec[2] and spec[2] > 0 then has_width = true; total = total + spec[2] end
  end
  -- paragraph columns only when some cell holds long text; numeric tables keep compact l / r columns
  local maxlen = 0
  for _, rows in ipairs({head_rows, body_rows}) do
    for _, row in ipairs(rows) do
      if not is_panel(row) then
        for _, cell in ipairs(row.cells) do
          maxlen = math.max(maxlen, #pandoc.utils.stringify(cell.contents))
        end
      end
    end
  end
  has_width = has_width and maxlen > 30
  local cols = {}
  for i, spec in ipairs(tbl.colspecs) do
    if has_width then
      local w = (spec[2] or 0) / total
      table.insert(cols, string.format('>{\\raggedright\\arraybackslash}p{\\dimexpr %.4f\\linewidth-2\\tabcolsep\\relax}', w))
    else
      local numeric = i > 1 and #body_rows > 0
      for _, row in ipairs(body_rows) do
        if not is_panel(row) and not is_numeric(pandoc.utils.stringify(row.cells[i].contents)) then numeric = false; break end
      end
      if spec[1] == 'AlignLeft' then numeric = false end  -- an explicit :--- in the markdown wins
      table.insert(cols, numeric and 'r' or 'l')
    end
  end

  local function line(row)
    local cells = {}
    for _, cell in ipairs(row.cells) do table.insert(cells, render(cell.contents)) end
    return table.concat(cells, ' & ') .. ' \\\\'
  end

  local out = {}
  local env = wide and 'table*' or 'table'
  local place = tbl.attr.classes:includes('here') and '[!htbp]' or '[tp]'  -- {.here}: appendix tables stay where they are written
  table.insert(out, '\\begin{' .. env .. '}' .. place)
  local size = tbl.attr.classes:includes('tight') and '\\scriptsize\\setlength{\\tabcolsep}{2pt}' or '\\footnotesize\\setlength{\\tabcolsep}{3pt}'
  table.insert(out, '\\centering' .. size)
  local caption = render(tbl.caption.long)
  if caption ~= '' then table.insert(out, '\\caption{' .. caption .. '}') end
  if tbl.attr.identifier ~= '' then table.insert(out, '\\label{' .. tbl.attr.identifier .. '}') end
  table.insert(out, '\\begin{tabular}{' .. table.concat(cols) .. '}')
  table.insert(out, '\\toprule')
  for _, row in ipairs(head_rows) do table.insert(out, line(row)) end
  if #head_rows > 0 then table.insert(out, '\\midrule') end
  -- {.grouped}: extra space before each row that starts a new group (non-empty first cell)
  local grouped = tbl.attr.classes:includes('grouped')
  for i, row in ipairs(body_rows) do
    if grouped and i > 1 and pandoc.utils.stringify(row.cells[1].contents) ~= '' then table.insert(out, '\\addlinespace[5pt]') end
    if is_panel(row) then
      if i > 1 then table.insert(out, '\\midrule') end
      table.insert(out, '\\multicolumn{' .. ncol .. '}{l}{\\textit{' .. render(row.cells[1].contents) .. '}} \\\\')
    else
      table.insert(out, line(row))
    end
  end
  table.insert(out, '\\bottomrule')
  table.insert(out, '\\end{tabular}')
  table.insert(out, '\\end{' .. env .. '}')
  return pandoc.RawBlock('latex', table.concat(out, '\n'))
end
