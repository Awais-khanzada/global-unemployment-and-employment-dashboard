import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")


def _no_data(ax, title, message="No data available for this selection"):
    ax.text(
        0.5, 0.5, message, ha="center", va="center", fontsize=11, color="#555555"
    )
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xticks([])
    ax.set_yticks([])


def make_chart(kind, df):
    # Exact same figure size for all charts (Pie Chart, Histogram, etc.)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    data = df.copy()

    if data.empty or "unemployment_rate" not in data.columns:
        _no_data(ax, kind)
        return fig

    col = "unemployment_rate"
    data = data.dropna(subset=[col])
    if data.empty:
        _no_data(ax, kind)
        return fig

    # 1. Pie Chart — Dynamic black percentage outside slices + clean legend
    if kind == "Pie Chart":
        avg_unemp = round(float(data[col].mean()), 2)
        remaining = round(max(0.0, 100.0 - avg_unemp), 2)

        wedges, texts, autotexts = ax.pie(
            [avg_unemp, remaining],
            labels=None,
            autopct="%1.2f%%",
            startangle=90,
            pctdistance=1.18,
            radius=0.80,
            colors=["#f59e0b", "#2563eb"],  # Amber Orange & Royal Blue
            wedgeprops={"edgecolor": "white", "linewidth": 1.5},
            textprops={"fontsize": 10, "color": "black", "fontweight": "bold"},
        )
        ax.legend(
            wedges,
            [
                f"Unemployed Labour Ratio ({avg_unemp:.2f}%)",
                f"Employed / Active Labour Ratio ({remaining:.2f}%)",
            ],
            loc="lower center",
            bbox_to_anchor=(0.5, -0.10),
            ncol=1,
            frameon=False,
            fontsize=10,
        )
        ax.set_title(
            f"Average Unemployment Rate: {avg_unemp:.2f}%",
            fontsize=12,
            fontweight="bold",
            pad=10,
        )
        ax.set_aspect("equal")

    # 2. Bar Chart (Average by Country)
    elif kind == "Bar Chart":
        bar_data = (
            data.groupby("country")[col].mean().sort_values(ascending=False).head(15)
        )
        if bar_data.empty:
            _no_data(ax, "Bar Chart")
        else:
            sns.barplot(x=bar_data.values, y=bar_data.index, ax=ax, palette="viridis")
            ax.set_title("Average Unemployment Rate by Country", fontsize=12, fontweight="bold")
            ax.set_xlabel("Unemployment Rate (%)", fontsize=10)
            ax.set_ylabel("Country", fontsize=10)

    # 3. Line Chart (Trend over Years)
    elif kind == "Line Chart":
        line_data = data.groupby("year")[col].mean().reset_index()
        if line_data.empty:
            _no_data(ax, "Line Chart")
        else:
            sns.lineplot(
                data=line_data,
                x="year",
                y=col,
                marker="o",
                ax=ax,
                color="#2563eb",
                linewidth=2,
            )
            ax.set_title("Unemployment Rate Trend Over Years", fontsize=12, fontweight="bold")
            ax.set_xlabel("Year", fontsize=10)
            ax.set_ylabel("Average Rate (%)", fontsize=10)

    # 4. Area Chart
    elif kind == "Area Chart":
        area_data = data.groupby("year")[col].mean().sort_index()
        if area_data.empty:
            _no_data(ax, "Area Chart")
        else:
            ax.fill_between(area_data.index, area_data.values, color="#3b82f6", alpha=0.35)
            ax.plot(area_data.index, area_data.values, color="#1d4ed8", linewidth=2)
            ax.set_title("Cumulative Trend (Area Chart)", fontsize=12, fontweight="bold")
            ax.set_xlabel("Year", fontsize=10)
            ax.set_ylabel("Average Rate (%)", fontsize=10)

    # 5. Histogram (Same size & level as Pie Chart)
    elif kind == "Histogram":
        sns.histplot(data[col], kde=True, ax=ax, color="#0ea5e9", bins=12)
        ax.set_title("Distribution of Unemployment Rates", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Unemployment Rate (%)", fontsize=10, labelpad=8)
        ax.set_ylabel("Frequency", fontsize=10, labelpad=8)

    # 6. Box Plot (Bubbles/outliers removed with showfliers=False)
    elif kind == "Box Plot":
        sns.boxplot(
            data=data,
            x="income_group",
            y=col,
            ax=ax,
            palette="Set2",
            showfliers=False,
        )
        ax.set_title("Unemployment Spread by Income Group", fontsize=12, fontweight="bold")
        ax.set_xlabel("Income Group", fontsize=10)
        ax.set_ylabel("Unemployment Rate (%)", fontsize=10)
        plt.xticks(rotation=15)

    # 7. Violin Plot
    elif kind == "Violin Plot":
        sns.violinplot(data=data, x="income_group", y=col, ax=ax, palette="muted")
        ax.set_title("Density Distribution by Income Group", fontsize=12, fontweight="bold")
        ax.set_xlabel("Income Group", fontsize=10)
        ax.set_ylabel("Unemployment Rate (%)", fontsize=10)
        plt.xticks(rotation=15)

    # 8. Scatter Plot
    elif kind == "Scatter Plot":
        sns.scatterplot(
            data=data,
            x="year",
            y=col,
            hue="income_group",
            ax=ax,
            alpha=0.8,
            s=60,
        )
        ax.set_title("Unemployment Rate Scatter by Year", fontsize=12, fontweight="bold")
        ax.set_xlabel("Year", fontsize=10)
        ax.set_ylabel("Unemployment Rate (%)", fontsize=10)

    # 9. Heatmap (Red color gradient)
    elif kind == "Heatmap":
        pivot = data.pivot_table(
            index="income_group", columns="year", values=col, aggfunc="mean"
        )
        if pivot.empty:
            _no_data(ax, "Heatmap")
        else:
            sns.heatmap(pivot, annot=False, cmap="Reds", ax=ax)
            ax.set_title("Unemployment Heatmap (Income Group vs Year)", fontsize=12, fontweight="bold")
            ax.set_xlabel("Year", fontsize=10)
            ax.set_ylabel("Income Group", fontsize=10)

    # 10. Count Plot
    elif kind == "Count Plot":
        sns.countplot(data=data, x="income_group", ax=ax, palette="Set2")
        ax.set_title("Record Count by Income Group", fontsize=12, fontweight="bold")
        ax.set_xlabel("Income Group", fontsize=10)
        ax.set_ylabel("Count", fontsize=10)
        plt.xticks(rotation=15)

    else:
        _no_data(ax, kind, message=f"Chart type '{kind}' not recognized.")

    fig.subplots_adjust(left=0.14, right=0.94, top=0.86, bottom=0.20)
    return fig