from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# Output directory
output_dir = Path(__file__).resolve().parents[1] / "reports" / "charts"
output_dir.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(14, 10))

fig.patch.set_facecolor("#F1F5F9")
ax.set_xlim(0, 14)
ax.set_ylim(0, 11)
ax.axis("off")


def draw_box(x, y, width, height, title, subtitle, colour):
    box = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.08,rounding_size=0.15",
        facecolor=colour,
        edgecolor="white",
        linewidth=2
    )

    ax.add_patch(box)

    ax.text(
        x + width / 2,
        y + height * 0.65,
        title,
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="white"
    )

    ax.text(
        x + width / 2,
        y + height * 0.28,
        subtitle,
        ha="center",
        va="center",
        fontsize=10,
        color="white"
    )


def arrow(x1, y1, x2, y2):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>",
            color="#475569",
            lw=2,
            mutation_scale=18
        )
    )


# Title
ax.text(
    7, 10.65,
    "WORKFORCE INTELLIGENCE",
    ha="center",
    fontsize=25,
    fontweight="bold",
    color="#0F172A"
)

ax.text(
    7, 10.2,
    "HR Analytics Platform | System Architecture",
    ha="center",
    fontsize=14,
    color="#475569"
)

# Data source
draw_box(
    3, 8.7, 8, 1.1,
    "Synthetic Workforce Data",
    "500 employees across eight departments",
    "#475569"
)

# Database
draw_box(
    3, 7.0, 8, 1.1,
    "PostgreSQL Database",
    "Employee records, payroll and absence data",
    "#2563EB"
)

# SQL processing
draw_box(
    3, 5.3, 8, 1.1,
    "SQL Processing & Reporting Views",
    "Data quality, cleaning, transformation and KPIs",
    "#0F766E"
)

# Python processing
draw_box(
    3, 3.6, 8, 1.1,
    "Python Analytics",
    "Pandas, SQLAlchemy, validation and visualisation",
    "#7C3AED"
)

# Output layer
draw_box(
    0.4, 1.7, 4.1, 1.2,
    "FastAPI",
    "REST API services",
    "#0369A1"
)

draw_box(
    4.95, 1.7, 4.1, 1.2,
    "Streamlit",
    "Interactive HR dashboards",
    "#DC2626"
)

draw_box(
    9.5, 1.7, 4.1, 1.2,
    "Reporting",
    "CSV, Excel and analytical charts",
    "#059669"
)

# Data flow
arrow(7, 8.7, 7, 8.1)
arrow(7, 7.0, 7, 6.4)
arrow(7, 5.3, 7, 4.7)

arrow(5, 3.6, 2.45, 2.9)
arrow(7, 3.6, 7, 2.9)
arrow(9, 3.6, 11.55, 2.9)

# Deployment and version control
draw_box(
    0.4, 0.25, 13.2, 0.9,
    "Docker | Git & GitHub",
    "Containerisation, reproducibility and version control",
    "#1E293B"
)

# Save diagram
output_file = output_dir / "06_system_architecture.png"

plt.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight",
    facecolor=fig.get_facecolor()
)

plt.close(fig)

print(f"Architecture diagram saved to: {output_file}")
