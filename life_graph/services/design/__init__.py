"""New apps that look right on the first try, whichever model builds them.

race-app docs/research/2026-12-03-new-app-design-decision.md, wave 1 items 1-4:
the design lives outside the model, as a design kit plus house rules, and the
same checks hold every model to it.

- ``kit``: style seed -> contrast-solved design kit (the design-kit/ Node package)
- ``contrast``: WCAG contrast, the kit's role pairs, the ``token_contrast`` and
  ``no_raw_colors`` verifiers
- ``house_rules``: the owner's universal UI rules, versioned, for every driver
- ``gallery``: style seeds imported from permissive packs, and describe -> seed
- ``new_app``: scaffold the starter template with a kit and register the project
"""
