import os
import traceback
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend to avoid threading issues
import matplotlib.pyplot as plt
import seaborn as sns
from student_analysis import (
    calculate_statistics,
    create_class_comparison_chart,
    create_subject_comparison_chart,
    create_statistics_summary_chart
)


def generate_visualizations(file_path="student_performance_dataset.csv"):
    """Generate visualization figures from the dataset.

    Returns a list of (figure, title, description) tuples.
    """
    visualizations = []

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")

    # Read file based on extension; support .csv and Excel formats
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == ".csv":
            df = pd.read_csv(file_path)
        elif ext in (".xls", ".xlsx"):
            df = pd.read_excel(file_path)
        else:
            # Try CSV first, then Excel
            try:
                df = pd.read_csv(file_path)
            except Exception:
                df = pd.read_excel(file_path)
    except Exception as e:
        print("Failed to read data file:", e)
        traceback.print_exc()
        raise

    # --- Calculate Statistics ---
    try:
        stats = calculate_statistics(df)
    except Exception as e:
        print(f"Warning: Could not calculate statistics: {e}")
        stats = {'overall': {'mean': 0, 'median': 0, 'std': 0}}

    # --- Data Preparation for Analysis ---
    assignment_cols = [col for col in df.columns if 'assignment' in col.lower()]
    test_cols = [col for col in df.columns if 'test' in col.lower()]
    exam_cols_list = [col for col in df.columns if col.lower().endswith('_exam')]

    # Guard against empty column groups
    if assignment_cols:
        df['Avg_Assignment_Score'] = df[assignment_cols].mean(axis=1)
    else:
        df['Avg_Assignment_Score'] = 0.0

    if test_cols:
        df['Avg_Test_Score'] = df[test_cols].mean(axis=1)
    else:
        df['Avg_Test_Score'] = 0.0

    if exam_cols_list:
        df['Avg_Exam_Score'] = df[exam_cols_list].mean(axis=1)
    else:
        df['Avg_Exam_Score'] = 0.0

    # --- 0. Grade Distribution: Histogram ---
    all_scores = []
    if assignment_cols:
        all_scores.extend(df[assignment_cols].values.flatten())
    if test_cols:
        all_scores.extend(df[test_cols].values.flatten())
    if exam_cols_list:
        all_scores.extend(df[exam_cols_list].values.flatten())
    all_scores = [s for s in all_scores if pd.notna(s)]

    if all_scores:
        plt.figure(figsize=(10, 6))
        plt.hist(all_scores, bins=30, color='#3498db', edgecolor='black', alpha=0.7)
        plt.title('Distribution of All Grades', fontsize=14)
        plt.xlabel('Score')
        plt.ylabel('Frequency')
        plt.grid(axis='y', linestyle='--', alpha=0.5)
        
        overall = stats['overall']
        fig0 = plt.gcf()
        title0 = "Grade Distribution Histogram"
        desc0 = f"Shows the frequency distribution of all grades across assessments. Mean: {overall['mean']:.2f}, Median: {overall['median']:.2f}, Std Dev: {overall['std']:.2f}. Wider spread indicates higher variability in student performance."
        visualizations.append((fig0, title0, desc0))

    # --- 0b. Grade Distribution: Boxplot by Class ---
    if 'class' in df.columns:
        plt.figure(figsize=(10, 6))
        class_scores_list = []
        class_names = []
        for cls in sorted(df['class'].unique()):
            class_data = df[df['class'] == cls]
            scores = []
            if assignment_cols:
                scores.extend(class_data[assignment_cols].values.flatten())
            if test_cols:
                scores.extend(class_data[test_cols].values.flatten())
            if exam_cols_list:
                scores.extend(class_data[exam_cols_list].values.flatten())
            scores = [s for s in scores if pd.notna(s)]
            if scores:
                class_scores_list.append(scores)
                class_names.append(str(cls))
        
        if class_scores_list:
            plt.boxplot(class_scores_list, labels=class_names)
            plt.title('Grade Distribution by Class (Boxplot)', fontsize=14)
            plt.ylabel('Score')
            plt.grid(axis='y', linestyle='--', alpha=0.5)
            
            fig0b = plt.gcf()
            title0b = "Grade Distribution Boxplot by Class"
            desc0b = "Boxplot comparison across classes. Box shows 25th-75th percentile, line is median. Outliers visible as individual points. Identifies which classes have more uniform vs. varied performance."
            visualizations.append((fig0b, title0b, desc0b))

    # Prepare data for the all-exam distribution plot (Section 1)
    if not exam_cols_list:
        print("Warning: no exam columns found (looking for '*_exam'). The exam distribution plot will be skipped.")
        exam_melted = pd.DataFrame(columns=['class', 'Subject', 'Score'])
    else:
        # Ensure 'class' exists
        if 'class' not in df.columns:
            df['class'] = 'Unknown'
        exam_melted = df.melt(id_vars='class', value_vars=exam_cols_list, var_name='Subject', value_name='Score')

    # Define orders for plots
    class_order = ['JSS1', 'JSS2', 'JSS3']
    stage_order = ['Assignment', 'Test', 'Exam']

    # --- 1. Grade Distributions (Boxplots for ALL Exam Scores by Class and Subject) ---
    plt.figure(figsize=(16, 9)) # Increased size for better visual separation

    # Uses 'husl' palette and swaps axes for better comparison
    sns.boxplot(x='Subject', y='Score', hue='class', data=exam_melted, palette='husl')
    plt.title('Distribution of All Exam Scores by Subject and Class', fontsize=16)
    plt.xlabel('Subject', fontsize=12)
    plt.ylabel('Exam Score', fontsize=12)

    # Rotate X-axis labels to prevent overlap
    plt.xticks(rotation=45, ha='right')

    # Place legend outside the plot for clarity
    plt.legend(title='Class', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout(rect=[0, 0, 1, 1]) # Adjust layout for legend
    fig1 = plt.gcf()
    title1 = "Exam Score Distribution by Subject and Class"
    # Build description with subject stats
    subject_stats_text = ""
    if 'subjects' in stats:
        top_subjects = sorted(stats['subjects'].items(), key=lambda x: x[1]['mean'], reverse=True)[:3]
        subject_stats_text = "\n\nTop performers: " + ", ".join([f"{s[0]} (μ={s[1]['mean']:.1f})" for s in top_subjects])
    desc1 = f"Shows the distribution of exam scores across all subjects, grouped by class. Useful for identifying performance patterns and outliers.{subject_stats_text}"
    visualizations.append((fig1, title1, desc1))


    # --- 2. Progress Over Time (Line Chart - Assignment -> Test -> Exam) ---
    progress_data = df.groupby('class')[['Avg_Assignment_Score', 'Avg_Test_Score', 'Avg_Exam_Score']].mean().reset_index()
    progress_melted = progress_data.melt('class', var_name='Assessment Stage', value_name='Average Score')
    progress_melted['Assessment Stage'] = progress_melted['Assessment Stage'].str.replace('Avg_', '', regex=False).str.replace('_Score', '', regex=False)

    progress_melted['Assessment Stage'] = pd.Categorical(progress_melted['Assessment Stage'], categories=stage_order, ordered=True)

    plt.figure(figsize=(10, 6))
    sns.lineplot(data=progress_melted, x='Assessment Stage', y='Average Score', hue='class', 
                 style='class', markers=True, dashes=False, palette='coolwarm')
    plt.title('Average Student Performance Progression (Assignment $\\to$ Test $\\to$ Exam)')
    plt.xlabel('Assessment Stage')
    plt.ylabel('Overall Average Score')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.legend(title='Class')
    fig2 = plt.gcf()
    title2 = "Performance Progression: Assignment → Test → Exam"
    # Calculate trend
    assign_avg = df['Avg_Assignment_Score'].mean() if 'Avg_Assignment_Score' in df.columns else 0
    test_avg = df['Avg_Test_Score'].mean() if 'Avg_Test_Score' in df.columns else 0
    exam_avg = df['Avg_Exam_Score'].mean() if 'Avg_Exam_Score' in df.columns else 0
    trend = "📈 Improving" if exam_avg > assign_avg else "📉 Declining" if exam_avg < assign_avg else "→ Stable"
    desc2 = f"Tracks student performance across assessment stages. Assignment avg: {assign_avg:.1f}, Test avg: {test_avg:.1f}, Exam avg: {exam_avg:.1f}. Trend: {trend}"
    visualizations.append((fig2, title2, desc2))

    # --- 3. Attendance Trends (Bar Chart) ---
    # Robust attendance column detection
    if 'attendance_percentage' in df.columns:
        att_col = 'attendance_percentage'
    elif 'attendance' in df.columns:
        att_col = 'attendance'
    else:
        att_col = None
        print("Warning: no attendance column found (looked for 'attendance_percentage' or 'attendance'). Attendance charts may be empty.")

    attendance_data = df.groupby('class')[att_col].mean().reset_index() if att_col else pd.DataFrame(columns=['class', att_col])

    plt.figure(figsize=(8, 6))
    sns.barplot(x='class', y=att_col if att_col else att_col, data=attendance_data, order=class_order, hue='class', palette='Set2', legend=False)
    plt.title('Average Attendance Rate by Class')
    plt.xlabel('Class')
    plt.ylabel('Average Attendance Percentage (%)')
    plt.ylim(0, 100)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    fig3 = plt.gcf()
    title3 = "Average Attendance Rate by Class"
    desc3 = "Compares attendance percentages across classes. Higher attendance typically correlates with better academic performance."
    visualizations.append((fig3, title3, desc3))

    # --- 4. Comparisons (Scatter Plot: Attendance vs Performance) ---
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x=att_col if att_col else 'attendance', y='Avg_Exam_Score', data=df, hue='class', 
                    style='class', palette='tab10', s=50)
    plt.title('Attendance Percentage vs. Overall Average Exam Score')
    plt.xlabel('Attendance Percentage (%)')
    plt.ylabel('Overall Average Exam Score')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(title='Class')
    fig4 = plt.gcf()
    title4 = "Attendance vs. Exam Performance"
    desc4 = "Reveals the relationship between attendance and exam scores. Points above the trend line indicate high achievers; below indicate at-risk students."
    visualizations.append((fig4, title4, desc4))

    # --- 5. Dashboards (Combine multiple plots) ---
    fig, axes = plt.subplots(1, 2, figsize=(18, 7))

    # Plot 1: Overall Average Exam Score Distribution
    sns.boxplot(x='class', y='Avg_Exam_Score', data=df, order=class_order, hue='class', palette='viridis', legend=False, ax=axes[0])
    axes[0].set_title('A. Overall Average Exam Score Distribution by Class')
    axes[0].set_xlabel('Class')
    axes[0].set_ylabel('Overall Average Exam Score')
    axes[0].grid(axis='y', linestyle='--', alpha=0.7)

    # Plot 2: Comparisons (Scatter Plot: Attendance vs Performance)
    sns.scatterplot(x=att_col if att_col else 'attendance', y='Avg_Exam_Score', data=df, hue='class', 
                    style='class', palette='tab10', s=50, ax=axes[1])
    axes[1].set_title('B. Attendance Percentage vs. Overall Average Exam Score')
    axes[1].set_xlabel('Attendance Percentage (%)')
    axes[1].set_ylabel('Overall Average Exam Score')
    axes[1].grid(True, linestyle='--', alpha=0.5)

    handles, labels = axes[1].get_legend_handles_labels()
    axes[1].legend(handles=handles, labels=labels, title='Class')

    plt.tight_layout()
    fig5 = plt.gcf()
    title5 = "Teacher Dashboard: Performance & Attendance Summary"
    desc5 = "Combined overview showing exam score distribution and attendance-performance correlation. Use for quick class assessment."
    visualizations.append((fig5, title5, desc5))

    # --- Analysis Visualizations ---
    # Class Comparison Chart
    try:
        fig_class, class_data = create_class_comparison_chart(df, stats)
        if fig_class is not None:
            title_class = "Class Performance Comparison"
            desc_class = "Bar chart comparing average performance scores across different classes. Shows which classes are performing above or below overall average."
            visualizations.append((fig_class, title_class, desc_class))
    except Exception as e:
        print(f"Warning: Could not create class comparison chart: {e}")

    # Subject Comparison Chart
    try:
        fig_subject, subject_data = create_subject_comparison_chart(stats)
        if fig_subject is not None:
            title_subject = "Subject Performance Rankings"
            desc_subject = "Horizontal bar chart ranking subjects by average performance. Identifies strongest and weakest subject areas for targeted intervention."
            visualizations.append((fig_subject, title_subject, desc_subject))
    except Exception as e:
        print(f"Warning: Could not create subject comparison chart: {e}")

    # Statistics Summary Chart
    try:
        fig_summary = create_statistics_summary_chart(stats)
        if fig_summary is not None:
            title_summary = "Statistical Summary of Performance"
            desc_summary = "4-panel overview showing mean, median, standard deviation, and score range. Provides comprehensive statistical context for performance evaluation."
            visualizations.append((fig_summary, title_summary, desc_summary))
    except Exception as e:
        print(f"Warning: Could not create statistics summary chart: {e}")

    return visualizations


if __name__ == "__main__":
    vizsualizations = generate_visualizations()
    print(f"Generated {len(vizsualizations)} visualizations")