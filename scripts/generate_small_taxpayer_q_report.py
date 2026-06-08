#!/usr/bin/env python
import argparse
import datetime as dt
import pathlib

import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def parse_date(value):
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    return dt.datetime.strptime(str(value)[:19], "%Y-%m-%d %H:%M:%S").date()


def quarter_label(start):
    q = (start.month - 1) // 3 + 1
    return f"{start.year}Q{q}"


def load_invoice_rows(path, start, end):
    wb = openpyxl.load_workbook(path, data_only=True)
    sheet_name = "发票基础信息" if "发票基础信息" in wb.sheetnames else wb.sheetnames[0]
    ws = wb[sheet_name]
    headers = [c.value for c in ws[1]]
    idx = {h: i for i, h in enumerate(headers)}
    required = ["开票日期", "销方识别号", "销方名称", "金额", "税额", "价税合计"]
    missing = [h for h in required if h not in idx]
    if missing:
        raise ValueError(f"invoice sheet missing columns: {missing}")

    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        raw_date = row[idx["开票日期"]] if len(row) > idx["开票日期"] else None
        if not raw_date:
            continue
        date = parse_date(raw_date)
        if start <= date <= end:
            rec = {h: row[i] if i < len(row) else None for i, h in enumerate(headers)}
            rec["_date"] = date
            rows.append(rec)
    if not rows:
        raise ValueError("no invoice rows found in requested period")
    return rows


def money_sum(rows, key):
    return round(sum(float(r.get(key) or 0) for r in rows), 2)


SERVICE_COLUMN = "服务、不动产和无形资产"
GOODS_LABOR_COLUMN = "货物及劳务"


def invoice_search_text(row):
    keys = [
        "项目名称", "货物或应税劳务、服务名称", "商品和服务税收分类简称",
        "税收分类名称", "税收分类编码", "规格型号", "备注",
    ]
    return " ".join(str(row.get(k) or "") for k in keys)


def classify_vat_column(row, default_column=SERVICE_COLUMN):
    """Classify small-taxpayer main-form column from invoice text.

    2026 rules use `劳务` narrowly for processing/repair/replacement services;
    ordinary services and construction services belong in the service-side column.
    """
    text = invoice_search_text(row)
    goods_labor_keywords = ["加工", "修理", "修配", "维修"]
    service_keywords = [
        "服务", "建筑", "施工", "工程", "泵送", "租赁", "运输", "装卸",
        "仓储", "咨询", "技术", "信息", "设计", "安装", "维护", "代理",
    ]
    if any(k in text for k in goods_labor_keywords):
        return GOODS_LABOR_COLUMN
    if any(k in text for k in service_keywords):
        return SERVICE_COLUMN
    return default_column


def money_sum_by_vat_column(rows, default_column=SERVICE_COLUMN):
    totals = {GOODS_LABOR_COLUMN: 0.0, SERVICE_COLUMN: 0.0}
    for row in rows:
        column = classify_vat_column(row, default_column)
        totals[column] += float(row.get("金额") or 0)
    return {k: round(v, 2) for k, v in totals.items()}


def fill_financial_report(template, output, rows, start, end, monthly_wages, monthly_fixed_cost):
    import win32com.client as win32

    seller_id = next(r["销方识别号"] for r in rows if r.get("销方识别号"))
    seller_name = next(r["销方名称"] for r in rows if r.get("销方名称"))
    revenue = money_sum(rows, "金额")
    total_with_tax = money_sum(rows, "价税合计")
    months = (end.year - start.year) * 12 + end.month - start.month + 1
    wages = monthly_wages * months
    fixed_cost = monthly_fixed_cost * months
    operating_cost = wages + fixed_cost
    profit = round(revenue - operating_cost, 2)

    excel = win32.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    try:
        src = excel.Workbooks.Open(str(template.resolve()))
        wb = excel.Workbooks.Add()
        while wb.Worksheets.Count < src.Worksheets.Count:
            wb.Worksheets.Add(After=wb.Worksheets(wb.Worksheets.Count))
        while wb.Worksheets.Count > src.Worksheets.Count:
            wb.Worksheets(wb.Worksheets.Count).Delete()
        for si in range(1, src.Worksheets.Count + 1):
            source = src.Worksheets(si)
            target = wb.Worksheets(si)
            target.Name = source.Name
            source.Cells.Copy(Destination=target.Cells)
            for c in range(1, source.UsedRange.Columns.Count + 1):
                target.Columns(c).ColumnWidth = source.Columns(c).ColumnWidth
            for r in range(1, source.UsedRange.Rows.Count + 1):
                target.Rows(r).RowHeight = source.Rows(r).RowHeight
        src.Close(False)

        for si in range(1, wb.Worksheets.Count + 1):
            ws = wb.Worksheets(si)
            if si == 1:
                ws.Range("D3").Value = seller_id
                ws.Range("H3").Value = seller_name
                ws.Range("D4").Value = start.isoformat()
                ws.Range("H4").Value = end.isoformat()
                zero_cells = [
                    "D7", "E7", "D10", "E10", "D11", "E11", "D12", "E12", "D14", "E14",
                    "D15", "E15", "D20", "E20", "D23", "E23", "D24", "E24", "D25", "E25",
                    "D26", "E26", "D27", "E27", "D28", "E28", "D29", "E29", "D30", "E30",
                    "D32", "E32", "D33", "E33", "D34", "E34", "D35", "E35", "H7", "I7",
                    "H8", "I8", "H9", "I9", "H10", "I10", "H11", "I11", "H12", "I12",
                    "H13", "I13", "H14", "I14", "H15", "I15", "H16", "I16", "H19", "I19",
                    "H20", "I20", "H21", "I21", "H22", "I22", "H32", "I32", "H33", "I33",
                    "H34", "I34",
                ]
                for addr in zero_cells:
                    ws.Range(addr).Value = 0
                ws.Range("D7").Value = profit
                ws.Range("E7").Value = 0
                ws.Range("H35").Value = profit
                ws.Range("I35").Value = 0
                formulas = {
                    "D21": "=SUM(D7:D20)", "E21": "=SUM(E7:E20)",
                    "D36": "=SUM(D23:D35)", "E36": "=SUM(E23:E35)",
                    "D37": "=D21+D36", "E37": "=E21+E36",
                    "H17": "=SUM(H7:H16)", "I17": "=SUM(I7:I16)",
                    "H23": "=SUM(H19:H22)", "I23": "=SUM(I19:I22)",
                    "H24": "=H17+H23", "I24": "=I17+I23",
                    "H36": "=SUM(H32:H35)", "I36": "=SUM(I32:I35)",
                    "H37": "=H24+H36", "I37": "=I24+I36",
                }
                for addr, formula in formulas.items():
                    ws.Range(addr).Formula = formula
            elif si == 2:
                ws.Range("D3").Value = seller_id
                ws.Range("F3").Value = seller_name
                ws.Range("D4").Value = start.isoformat()
                ws.Range("F4").Value = end.isoformat()
                for r in range(6, 38):
                    ws.Cells(r, 4).Value = 0
                    ws.Cells(r, 5).Value = 0
                ws.Range("D6").Value = revenue
                ws.Range("E6").Value = revenue
                ws.Range("D7").Value = operating_cost
                ws.Range("E7").Value = operating_cost
                formulas = {
                    "D26": "=D6-D7-D8-D16-D19-D23+D25",
                    "E26": "=E6-E7-E8-E16-E19-E23+E25",
                    "D35": "=D26+D27-D29",
                    "E35": "=E26+E27-E29",
                    "D37": "=D35-D36",
                    "E37": "=E35-E36",
                }
                for addr, formula in formulas.items():
                    ws.Range(addr).Formula = formula
            else:
                ws.Range("D3").Value = seller_id
                ws.Range("F3").Value = seller_name
                ws.Range("D4").Value = start.isoformat()
                ws.Range("F4").Value = end.isoformat()
                for r in range(7, 31):
                    ws.Cells(r, 4).Value = 0
                    ws.Cells(r, 5).Value = 0
                ws.Range("D7").Value = total_with_tax
                ws.Range("E7").Value = total_with_tax
                ws.Range("D10").Value = wages
                ws.Range("E10").Value = wages
                ws.Range("D12").Value = fixed_cost
                ws.Range("E12").Value = fixed_cost
                formulas = {
                    "D13": "=D7+D8-D9-D10-D11-D12",
                    "E13": "=E7+E8-E9-E10-E11-E12",
                    "D20": "=D15+D16+D17-D18-D19",
                    "E20": "=E15+E16+E17-E18-E19",
                    "D27": "=D22+D23-D24-D25-D26",
                    "E27": "=E22+E23-E24-E25-E26",
                    "D28": "=D13+D20+D27",
                    "E28": "=E13+E20+E27",
                    "D30": "=D28+D29",
                    "E30": "=E28+E29",
                }
                for addr, formula in formulas.items():
                    ws.Range(addr).Formula = formula
        excel.CalculateFull()
        wb.SaveAs(str(output.resolve()), FileFormat=56)
        wb.Close(False)
    finally:
        excel.Quit()


def write_tax_workbook(output, source_invoice, source_template, rows, start, end, monthly_wages, monthly_fixed_cost, levy_rate, default_vat_column):
    seller_id = next(r["销方识别号"] for r in rows if r.get("销方识别号"))
    seller_name = next(r["销方名称"] for r in rows if r.get("销方名称"))
    revenue = money_sum(rows, "金额")
    vat = money_sum(rows, "税额")
    total_with_tax = money_sum(rows, "价税合计")
    months = (end.year - start.year) * 12 + end.month - start.month + 1
    wages = monthly_wages * months
    fixed_cost = monthly_fixed_cost * months
    operating_cost = wages + fixed_cost
    profit = round(revenue - operating_cost, 2)
    exemption = round(revenue * levy_rate, 2)
    sales_by_column = money_sum_by_vat_column(rows, default_vat_column)
    exemption_by_column = {k: round(v * levy_rate, 2) for k, v in sales_by_column.items()}

    wb = Workbook()
    ws = wb.active
    ws.title = "填报汇总"
    ws.append(["项目", "金额/内容", "说明"])
    for row in [
        ["纳税人识别号", seller_id, "来自发票记录销方识别号"],
        ["纳税人名称", seller_name, "来自发票记录销方名称"],
        ["所属期", f"{start.isoformat()} 至 {end.isoformat()}", "申报期间"],
        ["发票不含税销售额", revenue, "期间内发票金额合计，红字按负数抵销"],
        ["发票税额", vat, "期间内发票税额合计"],
        ["价税合计/销售收现假设", total_with_tax, "现金流量表默认按已收款处理"],
        ["工资开支", wages, f"{monthly_wages:,.2f} 元/月 x {months} 个月"],
        ["固定成本", fixed_cost, f"{monthly_fixed_cost:,.2f} 元/月 x {months} 个月"],
        ["营业成本合计", operating_cost, "工资+固定成本"],
        ["净利润/期末现金假设", profit, "收入-工资-固定成本，未考虑其他项目"],
        [f"增值税主表{GOODS_LABOR_COLUMN}列销售额", sales_by_column[GOODS_LABOR_COLUMN], "按发票项目名称关键词预分类，需人工复核"],
        [f"增值税主表{SERVICE_COLUMN}列销售额", sales_by_column[SERVICE_COLUMN], "普通服务、建筑服务、租赁、泵送等通常归入此列"],
    ]:
        ws.append(row)

    ws = wb.create_sheet("增值税草稿")
    current_goods = sales_by_column[GOODS_LABOR_COLUMN]
    current_service = sales_by_column[SERVICE_COLUMN]
    current_goods_exemption = exemption_by_column[GOODS_LABOR_COLUMN]
    current_service_exemption = exemption_by_column[SERVICE_COLUMN]
    cumulative_goods = current_goods if start.month == 1 else "需按1月1日至所属期末数据计算"
    cumulative_service = current_service if start.month == 1 else "需按1月1日至所属期末数据计算"
    cumulative_goods_exemption = current_goods_exemption if start.month == 1 else "需按本年累计销售额计算"
    cumulative_service_exemption = current_service_exemption if start.month == 1 else "需按本年累计销售额计算"
    ws.append([
        "申报表位置",
        "货物及劳务-本期数",
        "服务、不动产和无形资产-本期数",
        "货物及劳务-本年累计",
        "服务、不动产和无形资产-本年累计",
        "口径/备注",
    ])
    for row in [
        ["标准小规模主表：第9栏 免税销售额", current_goods, current_service, cumulative_goods, cumulative_service, "第9栏汇总第10、11、12栏"],
        ["标准小规模主表：第11栏 未达起征点销售额", current_goods, current_service, cumulative_goods, cumulative_service, "适用于个体工商户且季度销售额未达起征点的常见场景"],
        ["标准小规模主表：第15栏 本期应纳税额", 0, 0, 0, 0, "未达起征点且未放弃免税时"],
        ["标准小规模主表：第17栏 本期免税额", current_goods_exemption, current_service_exemption, cumulative_goods_exemption, cumulative_service_exemption, "第17栏汇总第18、19栏"],
        ["标准小规模主表：第19栏 未达起征点免税额", current_goods_exemption, current_service_exemption, cumulative_goods_exemption, cumulative_service_exemption, f"销售额 x {levy_rate:.0%}"],
        ["标准小规模主表：第20栏 应纳税额合计", 0, 0, 0, 0, "第20栏=第15栏-第16栏"],
        ["标准小规模主表：第21栏 本期预缴税额", 0, 0, 0, 0, "如有跨区域建筑服务等预缴，按实际预缴额填写"],
        ["标准小规模主表：第22栏 本期应补（退）税额", 0, 0, 0, 0, "第22栏=第20栏-第21栏"],
        ["标准小规模主表：第23栏 城市维护建设税", 0, 0, None, None, "增值税应补税额为0时通常为0"],
        ["标准小规模主表：第24栏 教育费附加", 0, 0, None, None, "增值税应补税额为0时通常为0"],
        ["标准小规模主表：第25栏 地方教育附加", 0, 0, None, None, "增值税应补税额为0时通常为0"],
        ["江苏试点提示", None, None, None, None, "若电子税务局显示《增值税及附加税费申报表（试行）》，不得直接套用上述栏次，应按试行表和官方填写说明重新映射"],
    ]:
        ws.append(row)

    ws = wb.create_sheet("收入分类复核")
    ws.append(["开票日期", "数电发票号码", "购买方名称", "项目/分类文本", "金额", "建议主表列", "复核提示"])
    for r in sorted(rows, key=lambda item: item["_date"]):
        suggested = classify_vat_column(r, default_vat_column)
        text = invoice_search_text(r)
        ws.append([
            r["_date"].isoformat(), r.get("数电发票号码"), r.get("购买方名称"),
            text, r.get("金额"), suggested,
            "电子税务局自动带出不一致时，以业务实质、发票项目和官方口径复核",
        ])

    ws = wb.create_sheet("发票明细")
    ws.append(["开票日期", "数电发票号码", "购买方名称", "金额", "税额", "价税合计", "发票状态", "是否正数发票", "备注"])
    for r in sorted(rows, key=lambda item: item["_date"]):
        ws.append([
            r["_date"].isoformat(), r.get("数电发票号码"), r.get("购买方名称"),
            r.get("金额"), r.get("税额"), r.get("价税合计"), r.get("发票状态"),
            r.get("是否正数发票"), r.get("备注"),
        ])

    ws = wb.create_sheet("资料来源")
    ws.append(["来源", "内容"])
    ws.append(["发票文件", str(source_invoice)])
    ws.append(["财务报表模板", str(source_template)])
    ws.append(["注意", "本文件是申报草稿，不是提交凭证；提交前需按电子税务局自动带出数据复核。"])

    for sheet in wb.worksheets:
        for row in sheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(vertical="center", wrap_text=True)
                cell.border = Border(
                    left=Side(style="thin", color="DDDDDD"),
                    right=Side(style="thin", color="DDDDDD"),
                    top=Side(style="thin", color="DDDDDD"),
                    bottom=Side(style="thin", color="DDDDDD"),
                )
                if cell.row == 1:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="4F81BD")
                if isinstance(cell.value, (int, float)):
                    cell.number_format = "#,##0.00"
        for col in range(1, sheet.max_column + 1):
            letter = get_column_letter(col)
            max_len = max(len(str(sheet.cell(r, col).value or "")) for r in range(1, sheet.max_row + 1))
            sheet.column_dimensions[letter].width = min(max(max_len + 2, 12), 45)
    wb.save(output)


def main():
    parser = argparse.ArgumentParser(description="Generate small taxpayer quarterly e-tax filing drafts.")
    parser.add_argument("--invoice", required=True, type=pathlib.Path)
    parser.add_argument("--template", required=True, type=pathlib.Path)
    parser.add_argument("--period-start", required=True, type=lambda s: dt.date.fromisoformat(s))
    parser.add_argument("--period-end", required=True, type=lambda s: dt.date.fromisoformat(s))
    parser.add_argument("--monthly-wages", required=True, type=float)
    parser.add_argument("--monthly-fixed-cost", required=True, type=float)
    parser.add_argument("--levy-rate", type=float, default=0.03)
    parser.add_argument("--default-vat-column", choices=["service", "goods"], default="service")
    parser.add_argument("--output-dir", type=pathlib.Path, default=pathlib.Path("."))
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = load_invoice_rows(args.invoice, args.period_start, args.period_end)
    label = quarter_label(args.period_start)
    financial = args.output_dir / f"{label}-financial-report-draft.xls"
    tax = args.output_dir / f"{label}-tax-filing-draft.xlsx"
    default_vat_column = SERVICE_COLUMN if args.default_vat_column == "service" else GOODS_LABOR_COLUMN
    fill_financial_report(args.template, financial, rows, args.period_start, args.period_end, args.monthly_wages, args.monthly_fixed_cost)
    write_tax_workbook(tax, args.invoice, args.template, rows, args.period_start, args.period_end, args.monthly_wages, args.monthly_fixed_cost, args.levy_rate, default_vat_column)
    print(f"created: {financial}")
    print(f"created: {tax}")


if __name__ == "__main__":
    main()
