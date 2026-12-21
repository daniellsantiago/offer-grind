#let data = json(bytes(sys.inputs.at("cv")))
#let labels = data.labels

#let link-color = rgb("#3d8b40")
#let text-color = rgb("#111111")

#set document(
  title: data.header.full_name + " - CV",
  author: data.header.full_name,
)

#set page(
  paper: "a4",
  margin: (x: 1.8cm, y: 1.6cm),
)

#set text(
  font: (
    "Helvetica Neue",
    "Inter",
    "Roboto",
    "Liberation Sans",
    "Arial",
    "DejaVu Sans",
    "Libertinus Serif",
  ),
  size: 10pt,
  fill: text-color,
)

#set par(
  leading: 0.58em,
  spacing: 0.45em,
  justify: false,
)

#let styled-link(url, label) = {
  link(url)[#text(fill: link-color)[#underline(offset: 1.5pt, stroke: 0.5pt + link-color)[#label]]]
}

#let section-heading(title) = {
  block(sticky: true, above: 1.15em, below: 0.65em)[
    #text(size: 11pt, weight: "regular")[
      #underline(offset: 2pt, stroke: 0.7pt + text-color)[#title]
    ]
  ]
}

// Header
#block(below: 0.25em)[
  #text(size: 12pt, weight: "bold")[#upper(data.header.full_name)]
]

#let contact-parts = (data.header.email,)
#if data.header.phone != none {
  contact-parts.push(data.header.phone)
}
#if data.header.location != none {
  contact-parts.push(data.header.location)
}

#grid(
  columns: (1fr, auto),
  align: (left, right),
  column-gutter: 12pt,
  [#contact-parts.join("  ·  ")],
  [
    #if data.header.links.len() > 0 {
      data.header.links.map(item => styled-link(item.url, item.label)).join(h(10pt))
    }
  ],
)

// Optional top summary
#if data.summary != none {
  section-heading(labels.summary)
  par[#data.summary]
}

// Work Experience
#section-heading(labels.work_experience)

#for (idx, exp) in data.experiences.enumerate() {
  block(
    breakable: exp.bullets.len() > 5,
    above: if idx > 0 { 1.0em } else { 0pt },
    below: 0pt,
  )[
    #text(weight: "bold")[#exp.role] \
    #labels.company_prefix #if exp.company_url != none {
      styled-link(exp.company_url, exp.company)
    } else {
      exp.company
    } \
    #exp.date_range
    #if exp.bullets.len() > 0 {
      v(0.28em)
      for bullet in exp.bullets {
        block(above: 0.28em, below: 0.28em)[
          #grid(
            columns: (auto, 1fr),
            column-gutter: 0.35em,
            [-],
            [#bullet],
          )
        ]
      }
    }
    #if exp.stack.len() > 0 {
      block(above: 0.32em, below: 0pt)[
        #labels.stack_label: #exp.stack.join(", ")
      ]
    }
  ]
}

// Skills
#if data.skills != none and (data.skills.summary != none or data.skills.groups.len() > 0) {
  section-heading(labels.skills)
  if data.skills.summary != none {
    block(above: 0pt, below: 0.45em)[#data.skills.summary]
  }
  for group in data.skills.groups {
    block(above: 0.26em, below: 0.26em)[
      #grid(
        columns: (auto, 1fr),
        column-gutter: 0.35em,
        [-],
        [#group.category: #group.items.join(", ").],
      )
    ]
  }
}

// Education
#if data.education.len() > 0 {
  section-heading(labels.education)
  for (idx, edu) in data.education.enumerate() {
    if idx > 0 {
      v(0.45em)
    }
    block(breakable: false, spacing: 0pt)[
      #text(weight: "bold")[#edu.degree]#if edu.date_range != none {
        [  (#edu.date_range)]
      } \
      #if edu.institution_url != none {
        styled-link(edu.institution_url, edu.institution)
      } else {
        edu.institution
      }
    ]
  }
}

// Languages (optional)
#if data.languages.len() > 0 {
  section-heading(labels.languages)
  for item in data.languages {
    block(above: 0.18em, below: 0.18em)[
      #grid(
        columns: (auto, 1fr),
        column-gutter: 0.35em,
        [-],
        [#item.language: #item.proficiency],
      )
    ]
  }
}
