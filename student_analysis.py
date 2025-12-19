"""
Student Performance Analysis Module
Calculates statistics and insights from student performance data.
Includes visualization functions for displaying analysis on dashboard.
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend to avoid threading issues
import matplotlib.pyplot as plt
import seaborn as sns


def load_data(file_path="student_performance_dataset.csv"):
    """Load and return the dataset."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")
    
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == ".csv":
            return pd.read_csv(file_path)
        elif ext in (".xls", ".xlsx"):
            return pd.read_excel(file_path)
    except Exception as e:
        raise RuntimeError(f"Failed to load {file_path}: {e}")

# Data preprocessing (FinalExamMarks addition and missing-value imputation)
# moved into the main guard to ensure 'df' is defined before use.


def get_score_columns(df):
    """Extract assignment, test, and exam columns."""
    assignment_cols = [col for col in df.columns if 'assignment' in col.lower()]
    test_cols = [col for col in df.columns if 'test' in col.lower()]
    exam_cols = [col for col in df.columns if col.lower().endswith('_exam')]
    return assignment_cols, test_cols, exam_cols


def calculate_statistics(df):
    """Calculate comprehensive statistics per class and overall."""
    stats = {}
    
    assignment_cols, test_cols, exam_cols = get_score_columns(df)
    
    # Overall statistics
    all_scores = []
    if assignment_cols:
        all_scores.extend(df[assignment_cols].values.flatten())
    if test_cols:
        all_scores.extend(df[test_cols].values.flatten())
    if exam_cols:
        all_scores.extend(df[exam_cols].values.flatten())
    
    all_scores = [s for s in all_scores if pd.notna(s)]
    
    stats['overall'] = {
        'mean': np.mean(all_scores) if all_scores else 0,
        'median': np.median(all_scores) if all_scores else 0,
        'std': np.std(all_scores) if all_scores else 0,
        'min': np.min(all_scores) if all_scores else 0,
        'max': np.max(all_scores) if all_scores else 0,
    }
    
    # Per-class statistics
    if 'class' in df.columns:
        for class_name in df['class'].unique():
            class_data = df[df['class'] == class_name]
            class_scores = []
            
            if assignment_cols:
                class_scores.extend(class_data[assignment_cols].values.flatten())
            if test_cols:
                class_scores.extend(class_data[test_cols].values.flatten())
            if exam_cols:
                class_scores.extend(class_data[exam_cols].values.flatten())
            
            class_scores = [s for s in class_scores if pd.notna(s)]
            
            stats[str(class_name)] = {
                'mean': np.mean(class_scores) if class_scores else 0,
                'median': np.median(class_scores) if class_scores else 0,
                'std': np.std(class_scores) if class_scores else 0,
                'min': np.min(class_scores) if class_scores else 0,
                'max': np.max(class_scores) if class_scores else 0,
                'count': len(class_data),
            }
    
    # Per-subject statistics
    stats['subjects'] = {}
    for col in assignment_cols + test_cols + exam_cols:
        scores = df[col].dropna().values
        if len(scores) > 0:
            subject_name = col.replace('_assignment', '').replace('_test', '').replace('_exam', '').title()
            stats['subjects'][subject_name] = {
                'mean': np.mean(scores),
                'median': np.median(scores),
                'std': np.std(scores),
            }
    
    return stats


def format_statistics(stats):
    """Format statistics into readable text."""
    text = "📊 PERFORMANCE STATISTICS\n"
    text += "=" * 50 + "\n\n"
    
    # Overall
    text += "OVERALL:\n"
    overall = stats['overall']
    text += f"  Mean Score: {overall['mean']:.2f}\n"
    text += f"  Median Score: {overall['median']:.2f}\n"
    text += f"  Std Dev: {overall['std']:.2f}\n"
    text += f"  Range: {overall['min']:.2f} - {overall['max']:.2f}\n\n"
    
    # Per-class
    text += "BY CLASS:\n"
    for key, val in stats.items():
        if key not in ('overall', 'subjects') and isinstance(val, dict):
            text += f"  {key}:\n"
            text += f"    Mean: {val['mean']:.2f}, Median: {val['median']:.2f}, Std: {val['std']:.2f}\n"
    
    text += "\n"
    return text


def create_class_comparison_chart(df, stats):
    """Create a bar chart comparing mean scores by class."""
    class_data = []
    class_names = []
    
    for key, val in stats.items():
        if key not in ('overall', 'subjects') and 'mean' in val:
            class_names.append(str(key))
            class_data.append(val['mean'])
    
    if not class_data:
        return None, None
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(class_names, class_data, color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12'][:len(class_names)], alpha=0.8, edgecolor='black')
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}',
                ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    ax.set_ylabel('Average Score', fontsize=12)
    ax.set_xlabel('Class', fontsize=12)
    ax.set_title('Mean Performance by Class', fontsize=14, fontweight='bold')
    ax.set_ylim(0, max(class_data) * 1.15)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    
    return fig, class_data


def create_subject_comparison_chart(stats):
    """Create a horizontal bar chart comparing average scores by subject."""
    if 'subjects' not in stats or not stats['subjects']:
        return None, None
    
    subjects = []
    means = []
    
    for subject, data in sorted(stats['subjects'].items(), key=lambda x: x[1]['mean'], reverse=True):
        subjects.append(subject)
        means.append(data['mean'])
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(subjects, means, color='#9b59b6', alpha=0.8, edgecolor='black')
    
    # Add value labels
    for i, bar in enumerate(bars):
        width = bar.get_width()
        ax.text(width, bar.get_y() + bar.get_height()/2.,
                f' {width:.1f}',
                ha='left', va='center', fontsize=10, fontweight='bold')
    
    ax.set_xlabel('Average Score', fontsize=12)
    ax.set_title('Subject Performance Ranking', fontsize=14, fontweight='bold')
    ax.set_xlim(0, max(means) * 1.15)
    ax.grid(axis='x', linestyle='--', alpha=0.5)
    
    return fig, means


def create_statistics_summary_chart(stats):
    """Create a summary visualization of key statistics."""
    overall = stats['overall']
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle('Performance Statistics Summary', fontsize=16, fontweight='bold')
    
    # Mean score gauge
    ax = axes[0, 0]
    ax.barh(['Mean'], [overall['mean']], color='#3498db', alpha=0.8)
    ax.set_xlim(0, 100)
    ax.text(overall['mean'], 0, f"  {overall['mean']:.1f}", va='center', fontweight='bold')
    ax.set_xlabel('Score')
    ax.set_title('Mean Score')
    ax.grid(axis='x', linestyle='--', alpha=0.5)
    
    # Median vs Mean
    ax = axes[0, 1]
    categories = ['Mean', 'Median']
    values = [overall['mean'], overall['median']]
    ax.bar(categories, values, color=['#3498db', '#2ecc71'], alpha=0.8, edgecolor='black')
    for i, v in enumerate(values):
        ax.text(i, v + 1, f'{v:.1f}', ha='center', fontweight='bold')
    ax.set_ylabel('Score')
    ax.set_title('Mean vs Median')
    ax.set_ylim(0, max(values) * 1.15)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    
    # Std Dev
    ax = axes[1, 0]
    ax.barh(['Std Dev'], [overall['std']], color='#e74c3c', alpha=0.8)
    ax.text(overall['std'], 0, f"  {overall['std']:.1f}", va='center', fontweight='bold')
    ax.set_xlabel('Deviation')
    ax.set_title('Standard Deviation')
    ax.grid(axis='x', linestyle='--', alpha=0.5)
    
    # Score Range
    ax = axes[1, 1]
    score_range = overall['max'] - overall['min']
    ax.barh(['Range'], [score_range], color='#f39c12', alpha=0.8)
    ax.text(score_range, 0, f"  {overall['min']:.1f}-{overall['max']:.1f}", va='center', fontweight='bold', fontsize=9)
    ax.set_xlabel('Score Range')
    ax.set_title(f'Min-Max Range ({score_range:.1f} pts)')
    ax.grid(axis='x', linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    return fig


if __name__ == "__main__":
    df = load_data()

    # Ensure FinalExamMarks column exists (default = 0)
    if 'FinalExamMarks' not in df.columns:
        df['FinalExamMarks'] = 0

    # Report missing values before imputation
    print("\nMissing values per column BEFORE imputation:")
    print(df.isnull().sum())

    # Impute numeric columns with column means
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        df[col].fillna(df[col].mean(), inplace=True)

    print("\nMissing values AFTER imputation:")
    print(df.isnull().sum())

    stats = calculate_statistics(df)
    print(format_statistics(stats))
