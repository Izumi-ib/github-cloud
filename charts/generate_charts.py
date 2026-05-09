import csv
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'experiments', 'results.csv')
OUT_DIR = os.path.dirname(__file__)

def load_data():
    rows = []
    with open(DATA_FILE) as f:
        for row in csv.DictReader(f):
            row['human_steps'] = int(row['human_steps'])
            row['total_steps'] = int(row['total_steps'])
            row['time_seconds'] = int(row['time_seconds'])
            rows.append(row)
    return rows

def chart_time_comparison(rows):
    scenarios = ['Initial Deploy', 'New Release', 'Hotfix', 'Rollback', 'Pod Failure']
    manual = {r['scenario']: r['time_seconds'] for r in rows if r['variant'] == 'Manual'}
    auto   = {r['scenario']: r['time_seconds'] for r in rows if r['variant'] == 'Automated'}

    x = np.arange(len(scenarios))
    w = 0.35
    fig, ax = plt.subplots(figsize=(10, 6))
    b1 = ax.bar(x - w/2, [manual[s] for s in scenarios], w, label='Manual', color='#e74c3c')
    b2 = ax.bar(x + w/2, [auto[s]   for s in scenarios], w, label='Automated (CI/CD)', color='#2ecc71')

    ax.set_xlabel('Scenario')
    ax.set_ylabel('Time (seconds)')
    ax.set_title('Commit-to-Live Time: Manual vs Automated Deployment')
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, rotation=15, ha='right')
    ax.legend()
    ax.bar_label(b1, padding=3, fontsize=9)
    ax.bar_label(b2, padding=3, fontsize=9)
    ax.set_ylim(0, 230)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, 'time_comparison.png'), dpi=150)
    plt.close()
    print("Saved time_comparison.png")

def chart_human_steps(rows):
    scenarios = ['Initial Deploy', 'New Release', 'Hotfix', 'Rollback', 'Pod Failure']
    manual = {r['scenario']: r['human_steps'] for r in rows if r['variant'] == 'Manual'}
    auto   = {r['scenario']: r['human_steps'] for r in rows if r['variant'] == 'Automated'}

    x = np.arange(len(scenarios))
    w = 0.35
    fig, ax = plt.subplots(figsize=(10, 6))
    b1 = ax.bar(x - w/2, [manual[s] for s in scenarios], w, label='Manual', color='#e74c3c')
    b2 = ax.bar(x + w/2, [auto[s]   for s in scenarios], w, label='Automated (CI/CD)', color='#2ecc71')

    ax.set_xlabel('Scenario')
    ax.set_ylabel('Human Steps Required')
    ax.set_title('Operational Overhead: Human Steps per Scenario')
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios, rotation=15, ha='right')
    ax.legend()
    ax.bar_label(b1, padding=3, fontsize=9)
    ax.bar_label(b2, padding=3, fontsize=9)
    ax.set_ylim(0, 10)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, 'human_steps.png'), dpi=150)
    plt.close()
    print("Saved human_steps.png")

def chart_recovery_time(rows):
    labels = ['Pod Failure\n(Manual)', 'Pod Failure\n(Automated)', 'Rollback\n(Manual)', 'Rollback\n(Automated)']
    values = [25, 18, 66, 175]
    colors = ['#e74c3c', '#2ecc71', '#e74c3c', '#2ecc71']

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(labels, values, color=colors, width=0.5)
    ax.set_ylabel('Recovery Time (seconds)')
    ax.set_title('Recovery Time Comparison')
    ax.bar_label(bars, padding=3, fontsize=10, fmt='%ds')
    ax.set_ylim(0, 210)

    red_patch = mpatches.Patch(color='#e74c3c', label='Manual')
    green_patch = mpatches.Patch(color='#2ecc71', label='Automated')
    ax.legend(handles=[red_patch, green_patch])
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, 'recovery_time.png'), dpi=150)
    plt.close()
    print("Saved recovery_time.png")

def chart_summary_radar(rows):
    # Normalized scores 0-10: lower time/steps = higher score
    categories = ['Deploy Speed', 'Low Overhead', 'Rollback Speed', 'Consistency', 'Audit Trail']
    manual_scores    = [5, 2, 9, 4, 3]
    automated_scores = [6, 9, 4, 9, 9]

    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    manual_scores    = manual_scores + manual_scores[:1]
    automated_scores = automated_scores + automated_scores[:1]

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
    ax.plot(angles, manual_scores,    'o-', color='#e74c3c', linewidth=2, label='Manual')
    ax.fill(angles, manual_scores,    color='#e74c3c', alpha=0.15)
    ax.plot(angles, automated_scores, 'o-', color='#2ecc71', linewidth=2, label='Automated')
    ax.fill(angles, automated_scores, color='#2ecc71', alpha=0.15)
    ax.set_thetagrids(np.degrees(angles[:-1]), categories)
    ax.set_ylim(0, 10)
    ax.set_title('Pipeline Quality Radar (score 0–10, higher=better)', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, 'radar_chart.png'), dpi=150)
    plt.close()
    print("Saved radar_chart.png")

if __name__ == '__main__':
    rows = load_data()
    chart_time_comparison(rows)
    chart_human_steps(rows)
    chart_recovery_time(rows)
    chart_summary_radar(rows)
    print("All charts generated.")
