from ._meta import Guide, Page, Point, Section, Situation

working = Situation(summary="An agent works here.")
dangling = Guide(summary="Cites what does not exist.", title="Dangling", when=working)
steps = Section(summary="Steps", of=dangling, items=(Point("Look.", see=lambda: nothing),))
page = Page(summary="Cites it too.", path="PAGE.md", title="Page", when=working)
body = Section(summary="Body", of=page, items=(Point("Look.", see=lambda: nothing),))
