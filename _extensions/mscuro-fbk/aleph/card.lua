-- A homepage card: one link with an icon, a bold title and a description.
--   {{< card "Title" href=page.qmd icon=book text="What the page is about." >}}
-- icon is a Bootstrap Icons name without "bi-"; icon and text are optional.
return {
  ["card"] = function(args, kwargs)
    local function option(name)
      local value = pandoc.utils.stringify(kwargs[name] or "")
      return value ~= "" and value or nil
    end

    local title = args[1] and pandoc.utils.stringify(args[1])
    local href = option("href")
    if not title or not href then
      error('card needs a title and a link: {{< card "Title" href=page.qmd >}}')
    end

    local content = pandoc.Inlines({})
    local icon, text = option("icon"), option("text")
    if icon then
      content:insert(pandoc.Span({}, pandoc.Attr("", { "bi", "bi-" .. icon, "aleph-card-icon" }, { ["aria-hidden"] = "true" })))
    end
    content:insert(pandoc.Strong(title))
    if text then
      content:insert(pandoc.Space())
      content:insert(pandoc.Span(text))
    end
    return pandoc.Link(content, href, "", pandoc.Attr("", { "aleph-card" }))
  end,
}
