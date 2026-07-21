# PaperChart

> **Turn CSV files into beautiful publication-ready charts.**

PaperChart is a lightweight, open-source web application that transforms CSV tables into high-quality charts in just a few clicks.

Designed for researchers, teachers, students and professionals who need clear, customizable figures without relying on spreadsheets or complex statistical software.

---

## Features

- 📄 Import CSV files
- 👀 Instant data preview
- 📊 Bar charts
- 📈 Line charts
- 🔵 Scatter plots
- 📚 Multiple Y series
- 🎨 Custom colors for every series
- 🖼 Export as SVG (vector)
- 📷 Export as PNG (high resolution)
- 🐳 Docker-based deployment

---

## Screenshots

*Screenshots will be added soon.*

---

## Technology Stack

### Backend

- FastAPI
- pandas

### Frontend

- Next.js
- TypeScript
- Recharts

### Infrastructure

- Docker
- Docker Compose

---

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/paperchart.git
cd paperchart
```

Start the application:

```bash
docker compose up --build
```

Open:

Frontend

```
http://localhost:3000
```

Backend API

```
http://localhost:8000
```

---

## How it works

1. Upload a CSV file.
2. Preview the imported table.
3. Select the X axis.
4. Select one or more Y columns.
5. Choose the chart type.
6. Customize the colors.
7. Export the chart as SVG or PNG.

---

## Why PaperChart?

Many existing tools are powerful but often require complex interfaces or spreadsheet software.

PaperChart focuses on a single goal:

> **Load a CSV. Create a beautiful chart. Export it.**

Nothing more.

Nothing less.

---

## Roadmap

### Version 0.2

- Improved user interface
- Sidebar layout
- Better responsive design

### Version 0.3

- Fonts and themes
- Grid customization
- Better chart styling

### Version 0.4

- PDF export
- Publication presets
- Additional chart types

---

## Contributing

Contributions, bug reports and feature requests are welcome.

Feel free to open an Issue or submit a Pull Request.

---

## License

MIT License.

---

## Project Status

🚧 Active development

Current release:

**v0.1**
