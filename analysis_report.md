# Báo cáo phân tích dữ liệu

## 1. Dữ liệu `Financial Statement Anomaly Dataset.csv` (bộ số liệu tài chính)
- Tổng số bản ghi: 4000

### Phân bố nhãn tài chính
- Normal: 2816 bản ghi
- Anomaly: 801 bản ghi
- High Risk: 383 bản ghi

### Thống kê mỗi trường số
#### Total_Assets
- count: 4000
- mean: -0.0059
- median: 0.0000
- min: -0.9889
- max: 0.9864
- std: 0.5737

#### Total_Liabilities
- count: 4000
- mean: 0.0114
- median: 0.0000
- min: -0.9814
- max: 1.0352
- std: 0.5803

#### Revenue
- count: 4000
- mean: 0.0072
- median: 0.0000
- min: -1.0016
- max: 1.0212
- std: 0.5803

#### Operating_Expenses
- count: 4000
- mean: 0.0104
- median: 0.0000
- min: -0.9539
- max: 0.9878
- std: 0.5642

#### Net_Income
- count: 4000
- mean: -0.0102
- median: 0.0000
- min: -1.0718
- max: 1.0025
- std: 0.5953

#### Cash_Flow_Operating
- count: 4000
- mean: -0.0076
- median: 0.0000
- min: -1.0338
- max: 0.9719
- std: 0.5796

#### Cash_Flow_Investing
- count: 4000
- mean: -0.0080
- median: 0.0000
- min: -1.0278
- max: 1.0315
- std: 0.5901

#### Cash_Flow_Financing
- count: 4000
- mean: 0.0054
- median: 0.0000
- min: -0.9867
- max: 1.0144
- std: 0.5757

#### Current_Ratio
- count: 4000
- mean: -0.0110
- median: 0.0000
- min: -1.0174
- max: 1.0119
- std: 0.5828

#### Debt_to_Equity
- count: 4000
- mean: 0.0001
- median: 0.0000
- min: -1.0019
- max: 1.0065
- std: 0.5808

#### Gross_Margin
- count: 4000
- mean: 0.0114
- median: 0.0000
- min: -0.9732
- max: 0.9989
- std: 0.5723

#### Return_on_Assets
- count: 4000
- mean: 0.0009
- median: 0.0000
- min: -0.9645
- max: 0.9711
- std: 0.5632

#### Return_on_Equity
- count: 4000
- mean: -0.0039
- median: 0.0000
- min: -1.0163
- max: 1.0117
- std: 0.5824

### Giá trị trung bình theo mỗi trạng thái tài chính
#### Normal
- Total_Assets: -0.0057
- Total_Liabilities: 0.0060
- Revenue: 0.0052
- Operating_Expenses: 0.0110
- Net_Income: -0.0105
- Cash_Flow_Operating: -0.0130
- Cash_Flow_Investing: -0.0115
- Cash_Flow_Financing: -0.0123
- Current_Ratio: -0.0149
- Debt_to_Equity: 0.0084
- Gross_Margin: 0.0175
- Return_on_Assets: 0.0017
- Return_on_Equity: 0.0034

#### High Risk
- Total_Assets: 0.0157
- Total_Liabilities: 0.0366
- Revenue: 0.0354
- Operating_Expenses: 0.0196
- Net_Income: -0.0224
- Cash_Flow_Operating: -0.0076
- Cash_Flow_Investing: 0.0090
- Cash_Flow_Financing: 0.0721
- Current_Ratio: -0.0005
- Debt_to_Equity: 0.0010
- Gross_Margin: -0.0183
- Return_on_Assets: 0.0264
- Return_on_Equity: -0.0424

#### Anomaly
- Total_Assets: -0.0168
- Total_Liabilities: 0.0183
- Revenue: 0.0006
- Operating_Expenses: 0.0039
- Net_Income: -0.0032
- Cash_Flow_Operating: 0.0114
- Cash_Flow_Investing: -0.0039
- Cash_Flow_Financing: 0.0356
- Current_Ratio: -0.0022
- Debt_to_Equity: -0.0297
- Gross_Margin: 0.0041
- Return_on_Assets: -0.0140
- Return_on_Equity: -0.0108

### Hệ số tương quan giữa các trường số
- Current_Ratio vs Gross_Margin: -0.0439
- Cash_Flow_Investing vs Debt_to_Equity: 0.0409
- Net_Income vs Gross_Margin: -0.0400
- Cash_Flow_Operating vs Return_on_Equity: -0.0375
- Net_Income vs Debt_to_Equity: -0.0366
- Total_Assets vs Gross_Margin: -0.0363
- Current_Ratio vs Return_on_Equity: -0.0287
- Total_Liabilities vs Revenue: 0.0284

## 2. Dữ liệu `financial_audit_dataset.csv` (bộ dữ liệu tài liệu kiểm toán)
- Tổng số bản ghi: 2400
- Tổng số bản ghi bất thường: 269
- Tỷ lệ bất thường: 11.21%

### Phân bố loại tài liệu
- Transaction Log: 605 bản ghi, 78 bất thường (12.9%)
- Invoice: 605 bản ghi, 67 bất thường (11.1%)
- Contract: 598 bản ghi, 68 bất thường (11.4%)
- Financial Statement: 592 bản ghi, 56 bất thường (9.5%)

### Thống kê giá trị `Amount` cho hóa đơn (Invoice)
- Số lượng hóa đơn có giá trị `Amount`: 605
- Trung bình: 9538.80
- Trung vị: 6855.00
- Min: 120.00
- Max: 49544.00
- Độ lệch chuẩn: 8943.98

### Thống kê giá trị tiền tệ trích xuất từ `Text_Content`
- Tổng số giá trị tiền tệ phát hiện: 1832
- Trung bình: 12423.42
- Max: 99789.00
- Min: 1010.00

### Top 5 loại tài liệu có nhiều bản ghi bất thường nhất
- Transaction Log: 78 bản ghi bất thường
- Contract: 68 bản ghi bất thường
- Invoice: 67 bản ghi bất thường
- Financial Statement: 56 bản ghi bất thường

### Top 5 Project_ID có nhiều bản ghi bất thường nhất
- P1006: 23 bản ghi bất thường
- P1001: 17 bản ghi bất thường
- P1019: 16 bản ghi bất thường
- P1004: 16 bản ghi bất thường
- P1014: 15 bản ghi bất thường