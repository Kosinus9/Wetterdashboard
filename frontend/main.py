from nicegui import ui

@ui.page('/')
def main():
    ui.label('Wetterdashboard')

ui.run()