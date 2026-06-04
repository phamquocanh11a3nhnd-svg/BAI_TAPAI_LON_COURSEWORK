import csv
import math
import os
import re
import statistics
from collections import Counter, defaultdict

BASE_DIR = r"D:\đại học năm nhất\DỮ LIỆU AI CHO KẾ TOÁN\BÀI TẬP LỚN (COURSEWORK)"
AUDIT_FILE = os.path.join(BASE_DIR, "Financial Statement Anomaly Dataset.csv")
DOCUMENT_FILE = os.path.join(BASE_DIR, "financial_audit_dataset.csv")
REPORT_FILE = os.path.join(BASE_DIR, "analysis_report.md")


def safe_float(value):
    try:
        return float(value)
    except Exception:
        return None


def parse_dollar_values(text):
    if not text:
        return []
    return [float(m.replace(",", "")) for m in re.findall(r"\$([0-9,]+(?:\.[0-9]+)?)", text)]


def summarize_document_anomaly_dataset(path):
    counts = Counter()
    anomaly_counts = Counter()
    invoice_amounts = []
    amount_missing = 0
    text_dollar_values = []
    project_anomaly_counts = Counter()

    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            doc_type = row.get("Document_Type", "Unknown")
            counts[doc_type] += 1
            anomaly_value = row.get("Anomaly_Label", "0").strip()
            is_anomaly = anomaly_value in ("1", "True", "true", "yes", "Yes")
            if is_anomaly:
                anomaly_counts[doc_type] += 1
                project_anomaly_counts[row.get("Project_ID", "Unknown")] += 1
            amount = safe_float(row.get("Amount", ""))
            if amount is None:
                amount_missing += 1
            else:
                invoice_amounts.append(amount)
            text_dollar_values.extend(parse_dollar_values(row.get("Text_Content", "")))

    invoice_stats = {}
    if invoice_amounts:
        invoice_stats = {
            "count": len(invoice_amounts),
            "mean": statistics.mean(invoice_amounts),
            "median": statistics.median(invoice_amounts),
            "min": min(invoice_amounts),
            "max": max(invoice_amounts),
            "std": statistics.pstdev(invoice_amounts),
        }

    text_dollar_stats = {}
    if text_dollar_values:
        text_dollar_stats = {
            "count": len(text_dollar_values),
            "mean": statistics.mean(text_dollar_values),
            "median": statistics.median(text_dollar_values),
            "min": min(text_dollar_values),
            "max": max(text_dollar_values),
            "std": statistics.pstdev(text_dollar_values),
        }

    total_anomalies = sum(anomaly_counts.values())
    total_rows = sum(counts.values())
    anomaly_rate = total_anomalies / total_rows if total_rows else 0.0

    return {
        "total_rows": total_rows,
        "document_type_counts": counts,
        "anomaly_counts_by_type": anomaly_counts,
        "total_anomalies": total_anomalies,
        "anomaly_rate": anomaly_rate,
        "invoice_amount_stats": invoice_stats,
        "amount_missing": amount_missing,
        "text_dollar_stats": text_dollar_stats,
        "top_anomalous_document_types": anomaly_counts.most_common(5),
        "top_anomalous_projects": project_anomaly_counts.most_common(5),
    }


def pearson_correlation(x, y):
    if len(x) != len(y) or len(x) < 2:
        return None
    mean_x = statistics.mean(x)
    mean_y = statistics.mean(y)
    numerator = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
    denominator = math.sqrt(sum((a - mean_x) ** 2 for a in x)) * math.sqrt(sum((b - mean_y) ** 2 for b in y))
    if denominator == 0:
        return None
    return numerator / denominator


def summarize_financial_audit_metrics(path):
    status_counts = Counter()
    feature_values = defaultdict(list)
    feature_names = []

    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        feature_names = [name for name in reader.fieldnames if name != "Financial_Status"]
        for row in reader:
            status = row.get("Financial_Status", "Unknown")
            status_counts[status] += 1
            for feature in feature_names:
                value = safe_float(row.get(feature, ""))
                if value is not None:
                    feature_values[feature].append(value)

    feature_summary = {}
    for feature, values in feature_values.items():
        if values:
            feature_summary[feature] = {
                "count": len(values),
                "mean": statistics.mean(values),
                "median": statistics.median(values),
                "min": min(values),
                "max": max(values),
                "std": statistics.pstdev(values),
            }

    status_mean = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            status = row.get("Financial_Status", "Unknown")
            status_mean.setdefault(status, defaultdict(list))
            for feature in feature_names:
                value = safe_float(row.get(feature, ""))
                if value is not None:
                    status_mean[status][feature].append(value)

    status_mean = {
        status: {feature: (statistics.mean(values) if values else None) for feature, values in features.items()}
        for status, features in status_mean.items()
    }

    correlations = {}
    for i, feature_x in enumerate(feature_names):
        for feature_y in feature_names[i + 1 :]:
            corr = pearson_correlation(feature_values[feature_x], feature_values[feature_y])
            correlations[f"{feature_x} vs {feature_y}"] = corr

    return {
        "rows": sum(status_counts.values()),
        "status_counts": status_counts,
        "feature_summary": feature_summary,
        "status_mean": status_mean,
        "correlations": correlations,
    }


def write_report(path, income_summary, document_summary):
    lines = [
        "# Báo cáo phân tích dữ liệu",
        "",
        "## 1. Dữ liệu `Financial Statement Anomaly Dataset.csv` (bộ số liệu tài chính)",
        f"- Tổng số bản ghi: {income_summary['rows']}",
        "",
        "### Phân bố nhãn tài chính",
    ]
    for status, count in income_summary["status_counts"].most_common():
        lines.append(f"- {status}: {count} bản ghi")

    lines += [
        "",
        "### Thống kê mỗi trường số",
    ]
    for feature, stats in income_summary["feature_summary"].items():
        lines.append(f"#### {feature}")
        lines.append(f"- count: {stats['count']}")
        lines.append(f"- mean: {stats['mean']:.4f}")
        lines.append(f"- median: {stats['median']:.4f}")
        lines.append(f"- min: {stats['min']:.4f}")
        lines.append(f"- max: {stats['max']:.4f}")
        lines.append(f"- std: {stats['std']:.4f}")
        lines.append("")

    lines += [
        "### Giá trị trung bình theo mỗi trạng thái tài chính",
    ]
    for status, stats in income_summary["status_mean"].items():
        lines.append(f"#### {status}")
        for feature, value in stats.items():
            lines.append(f"- {feature}: {value:.4f}" if value is not None else f"- {feature}: Không có dữ liệu")
        lines.append("")

    lines += [
        "### Hệ số tương quan giữa các trường số",
    ]
    for key, corr in sorted(income_summary["correlations"].items(), key=lambda item: (item[1] is None, abs(item[1]) if item[1] is not None else 0), reverse=True)[:8]:
        lines.append(f"- {key}: {corr:.4f}" if corr is not None else f"- {key}: Không xác định")

    lines += [
        "",
        "## 2. Dữ liệu `financial_audit_dataset.csv` (bộ dữ liệu tài liệu kiểm toán)",
        f"- Tổng số bản ghi: {document_summary['total_rows']}",
        f"- Tổng số bản ghi bất thường: {document_summary['total_anomalies']}",
        f"- Tỷ lệ bất thường: {document_summary['anomaly_rate']:.2%}",
        "",
        "### Phân bố loại tài liệu",
    ]
    for doc_type, count in document_summary["document_type_counts"].most_common():
        anomalies = document_summary["anomaly_counts_by_type"].get(doc_type, 0)
        rate = anomalies / count if count else 0.0
        lines.append(f"- {doc_type}: {count} bản ghi, {anomalies} bất thường ({rate:.1%})")

    lines += [
        "",
        "### Thống kê giá trị `Amount` cho hóa đơn (Invoice)",
    ]
    if document_summary["invoice_amount_stats"]:
        stats = document_summary["invoice_amount_stats"]
        lines += [
            f"- Số lượng hóa đơn có giá trị `Amount`: {stats['count']}",
            f"- Trung bình: {stats['mean']:.2f}",
            f"- Trung vị: {stats['median']:.2f}",
            f"- Min: {stats['min']:.2f}",
            f"- Max: {stats['max']:.2f}",
            f"- Độ lệch chuẩn: {stats['std']:.2f}",
        ]
    else:
        lines.append("- Không có giá trị Amount khả dụng để tính toán.")

    lines += [
        "",
        "### Thống kê giá trị tiền tệ trích xuất từ `Text_Content`",
    ]
    if document_summary["text_dollar_stats"]:
        stats = document_summary["text_dollar_stats"]
        lines += [
            f"- Tổng số giá trị tiền tệ phát hiện: {stats['count']}",
            f"- Trung bình: {stats['mean']:.2f}",
            f"- Max: {stats['max']:.2f}",
            f"- Min: {stats['min']:.2f}",
        ]
    else:
        lines.append("- Không tìm thấy các giá trị tiền tệ trong cột Text_Content.")

    lines += [
        "",
        "### Top 5 loại tài liệu có nhiều bản ghi bất thường nhất",
    ]
    for doc_type, count in document_summary["top_anomalous_document_types"]:
        lines.append(f"- {doc_type}: {count} bản ghi bất thường")

    lines += [
        "",
        "### Top 5 Project_ID có nhiều bản ghi bất thường nhất",
    ]
    for project_id, count in document_summary["top_anomalous_projects"]:
        lines.append(f"- {project_id}: {count} bản ghi bất thường")

    with open(path, "w", encoding="utf-8") as report:
        report.write("\n".join(lines))


if __name__ == "__main__":
    audit_summary = summarize_financial_audit_metrics(AUDIT_FILE)
    document_summary = summarize_document_anomaly_dataset(DOCUMENT_FILE)
    write_report(REPORT_FILE, audit_summary, document_summary)
    print(f"Báo cáo đã được tạo tại: {REPORT_FILE}")
