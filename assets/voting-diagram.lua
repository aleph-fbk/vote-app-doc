-- The voting diagram:  {{< voting-diagram >}}
-- Puts voting-diagram.svg on the page, with the phase buttons above it.
-- voting-diagram.js makes it interactive and lists the messages below it.
local phases = { "Setup", "Enrollment", "Credentials", "Voting", "Tallying" }

return {
  ["voting-diagram"] = function()
    local file = assert(io.open(quarto.project.directory .. "/assets/voting-diagram.svg"))
    local svg = file:read("a")
    file:close()

    local buttons = '<button type="button" data-select="">All phases</button>'
    for number, name in ipairs(phases) do
      buttons = buttons .. string.format(
        '<button type="button" class="phase-%d" id="voting-%d" data-select="%d"><span class="vote-tag">%d</span>%s</button>',
        number, number, number, number, name)
    end

    quarto.doc.add_html_dependency({
      name = "voting-diagram",
      stylesheets = { "voting-diagram.css" },
      scripts = { "voting-diagram.js" },
    })
    return pandoc.RawBlock("html", [[
<figure class="vote" id="voting-diagram" aria-label="Voting phases">
<div class="vote-head">
<div class="vote-phases" role="group" aria-label="Phases">]] .. buttons .. [[</div>
<button type="button" class="vote-full" aria-label="Full screen" title="Full screen" hidden><i class="bi bi-arrows-fullscreen" aria-hidden="true"></i></button>
</div>
<div class="vote-drawing">]] .. svg .. [[</div>
<div aria-live="polite">
<p class="vote-about">Select a phase or an actor to see its messages.</p>
<table class="vote-messages" hidden>
<thead><tr><th scope="col">Step</th><th scope="col">From, to</th><th scope="col">Message</th></tr></thead>
<tbody></tbody>
</table>
</div>
</figure>]])
  end,
}
