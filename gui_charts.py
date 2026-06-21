"""
gui_charts.py
--------------
Builds the bar, pie, and line charts using matplotlib and embeds them in a
tkinter window. All data comes from database.py aggregate functions.
"""

import tkinter as tk
from tkinter import ttk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import MaxNLocator

import database

CHART_COLORS = {
    "Active": "#2E7D32",
    "Inactive": "#C62828",
    "Pending": "#EF6C00",
    "Male": "#1565C0",
    "Female": "#6A1B9A",
    "line": "#1565C0",
    "line_fill": "#BBDEFB",
}

STATUS_FALLBACK = ["#2E7D32", "#C62828", "#EF6C00", "#1565C0"]
GENDER_FALLBACK = ["#1565C0", "#6A1B9A", "#00838F", "#558B2F"]


class ChartsWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Academic Portal - Charts")
        self.root.geometry("980x680")
        self.root.minsize(900, 620)
        self.build_widgets()

    def build_widgets(self):
        header = tk.Frame(self.root, bg="#F5F7FA")
        header.pack(fill="x")
        tk.Label(
            header,
            text="Enrollment Analytics",
            font=("Segoe UI", 14, "bold"),
            bg="#F5F7FA",
            fg="#1F2937",
        ).pack(anchor="w", padx=16, pady=(14, 4))
        tk.Label(
            header,
            text=f"Academic year {database.ACADEMIC_YEAR}  |  20 sample students across 12 months",
            font=("Segoe UI", 10),
            bg="#F5F7FA",
            fg="#6B7280",
        ).pack(anchor="w", padx=16, pady=(0, 12))

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        bar_tab = tk.Frame(notebook, bg="#FFFFFF")
        pie_tab = tk.Frame(notebook, bg="#FFFFFF")
        line_tab = tk.Frame(notebook, bg="#FFFFFF")

        notebook.add(bar_tab, text="Students by status")
        notebook.add(pie_tab, text="Gender distribution")
        notebook.add(line_tab, text="Monthly enrollments")

        self.draw_bar_chart(bar_tab)
        self.draw_pie_chart(pie_tab)
        self.draw_line_chart(line_tab)

    def create_figure(self):
        figure = Figure(figsize=(8.5, 5.5), dpi=100, facecolor="#FFFFFF")
        return figure

    def style_axis(self, axis):
        axis.set_facecolor("#FFFFFF")
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.spines["left"].set_color("#D1D5DB")
        axis.spines["bottom"].set_color("#D1D5DB")
        axis.tick_params(colors="#374151", labelsize=10)
        axis.title.set_fontsize(13)
        axis.title.set_fontweight("bold")
        axis.title.set_color("#111827")
        axis.xaxis.label.set_color("#374151")
        axis.yaxis.label.set_color("#374151")
        axis.grid(axis="y", linestyle="--", linewidth=0.8, alpha=0.45, color="#D1D5DB")
        axis.set_axisbelow(True)

    def embed_figure(self, figure, parent):
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)

    def draw_bar_chart(self, parent):
        data = database.count_by_status()
        statuses = list(data.keys())
        counts = list(data.values())
        colors = [CHART_COLORS.get(status, STATUS_FALLBACK[index % len(STATUS_FALLBACK)])
                  for index, status in enumerate(statuses)]

        figure = self.create_figure()
        axis = figure.add_subplot(111)
        self.style_axis(axis)

        bars = axis.bar(statuses, counts, color=colors, width=0.55, edgecolor="#FFFFFF", linewidth=1.2)
        axis.set_title("Student Count by Enrollment Status")
        axis.set_xlabel("Status")
        axis.set_ylabel("Number of students")
        axis.yaxis.set_major_locator(MaxNLocator(integer=True))
        axis.set_ylim(0, max(counts, default=1) + 1)

        for bar, count in zip(bars, counts):
            axis.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.08,
                str(count),
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold",
                color="#111827",
            )

        figure.tight_layout(pad=1.4)
        self.embed_figure(figure, parent)

    def draw_pie_chart(self, parent):
        data = database.count_by_gender()
        labels = list(data.keys())
        sizes = list(data.values())
        colors = [CHART_COLORS.get(label, GENDER_FALLBACK[index % len(GENDER_FALLBACK)])
                  for index, label in enumerate(labels)]

        figure = self.create_figure()
        axis = figure.add_subplot(111)
        axis.set_facecolor("#FFFFFF")

        wedges, texts, autotexts = axis.pie(
            sizes,
            labels=None,
            colors=colors,
            autopct="%1.1f%%",
            startangle=90,
            pctdistance=0.78,
            wedgeprops={"width": 0.42, "edgecolor": "#FFFFFF", "linewidth": 1.5},
        )
        axis.set_title("Gender Distribution", fontsize=13, fontweight="bold", color="#111827", pad=16)

        legend_labels = [f"{label} ({count})" for label, count in zip(labels, sizes)]
        axis.legend(
            wedges,
            legend_labels,
            title="Gender",
            loc="center left",
            bbox_to_anchor=(1.02, 0.5),
            frameon=False,
            fontsize=10,
            title_fontsize=10,
        )

        for autotext in autotexts:
            autotext.set_color("#FFFFFF")
            autotext.set_fontsize(9)
            autotext.set_fontweight("bold")

        figure.tight_layout(pad=1.4)
        self.embed_figure(figure, parent)

    def draw_line_chart(self, parent):
        month_data = database.monthly_enrollment_counts()
        months = [label for label, _count in month_data]
        counts = [count for _label, count in month_data]

        figure = self.create_figure()
        axis = figure.add_subplot(111)
        self.style_axis(axis)
        axis.grid(axis="x", linestyle="--", linewidth=0.8, alpha=0.35, color="#D1D5DB")

        axis.plot(
            months,
            counts,
            marker="o",
            markersize=7,
            linewidth=2.4,
            color=CHART_COLORS["line"],
            markerfacecolor="#FFFFFF",
            markeredgewidth=2,
            markeredgecolor=CHART_COLORS["line"],
            zorder=3,
        )
        axis.fill_between(
            range(len(months)),
            counts,
            color=CHART_COLORS["line_fill"],
            alpha=0.35,
            zorder=2,
        )

        axis.set_title(f"{database.ACADEMIC_YEAR} Monthly Enrollment Trend")
        axis.set_xlabel("Month")
        axis.set_ylabel("New enrollments")
        axis.set_xticks(range(len(months)))
        axis.set_xticklabels(months)
        axis.yaxis.set_major_locator(MaxNLocator(integer=True))
        axis.set_ylim(0, max(counts, default=1) + 1)

        for index, count in enumerate(counts):
            if count > 0:
                axis.text(index, count + 0.08, str(count), ha="center", va="bottom", fontsize=9, color="#374151")

        figure.tight_layout(pad=1.4)
        self.embed_figure(figure, parent)
