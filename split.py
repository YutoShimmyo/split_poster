import pathlib
import pypdf
import sys # exit() を使うためにインポート

# 1. inputフォルダの定義とPDFファイルの選択ロジック
input_dir = pathlib.Path("input")
pathlib.Path.mkdir(input_dir, exist_ok=True) # フォルダがなければ作成

# inputフォルダ内のPDFファイルを取得
# .glob()でサブディレクトリは検索せず、直下の.pdfファイルのみを検索
pdf_files = sorted(list(input_dir.glob("*.pdf")))

if not pdf_files:
    print(f"エラー: '{input_dir}' フォルダ内にPDFファイルが見つかりませんでした。")
    print("PDFファイルを入れてから再度実行してください。")
    sys.exit()

# ユーザーに選択肢を表示
print("--- 分割したいPDFファイルを選択してください ---")
for i, path in enumerate(pdf_files):
    # ファイル名のみを表示
    print(f"[{i + 1}]: {path.name}")
print("------------------------------------------")

# ユーザー入力ループ
while True:
    try:
        selection = input("選択番号を入力してください: ")
        
        # 入力が空文字列の場合はループ続行
        if not selection:
            continue
            
        choice_index = int(selection) - 1
        
        if 0 <= choice_index < len(pdf_files):
            pdf_path = pdf_files[choice_index]
            print(f"「{pdf_path.name}」を選択しました。")
            break
        else:
            print("無効な番号です。リスト内の番号を入力してください。")
    except ValueError:
        print("数値で入力してください。")

# 選択されたPDFファイルを開く
# (変更前) pdf_path = input("Please input pdf path: ")
pdf_file = open(pdf_path, "rb")
pdf_reader = pypdf.PdfReader(pdf_file)

# Output directory
outdir = pathlib.Path("output")
pathlib.Path.mkdir(outdir, exist_ok=True)

# Confirm pdf size
base_page = pdf_reader.pages[0]
doc_width = base_page.cropbox.width
doc_height = base_page.cropbox.height
print(f"Original Size: {doc_width} x {doc_height}")

# --- 分割数の設定 ---
NUM_COLS = 2  # 横に2分割
NUM_ROWS = 4  # 縦に4分割

# 1カットあたりのサイズを計算
col_width = doc_width / NUM_COLS
row_height = doc_height / NUM_ROWS

# まとめて保存するためのWriter
merged_writer = pypdf.PdfWriter()

print(f"Splitting into {NUM_COLS} columns x {NUM_ROWS} rows...")

# Loop for Rows (縦方向: 上から下へ)
for r in range(NUM_ROWS):
    # Loop for Cols (横方向: 左から右へ)
    for c in range(NUM_COLS):
        # ページオブジェクトを都度取得（変更を加えるため）
        # ※オリジナルのコードは常に1ページ目(pdf_reader.pages[0])を分割していますが、
        #   複数のページを処理したい場合は、このループの外側にもう一つページ数でループが必要です。
        p1 = pdf_reader.pages[0]
        
        # --- 座標計算 ---
        x_left = c * col_width
        x_right = (c + 1) * col_width
        
        y_top = doc_height - (r * row_height)
        y_bottom = doc_height - ((r + 1) * row_height)
        
        print(f"Row:{r}, Col:{c} -> X:{x_left:.1f}~{x_right:.1f}, Y:{y_bottom:.1f}~{y_top:.1f}")

        # 切り出し範囲(MediaBox)を設定
        p1.mediabox.lower_left = (x_left, y_bottom)
        p1.mediabox.upper_right = (x_right, y_top)

        # 統合ファイル用に追加
        merged_writer.add_page(p1)

# 最後に結合版を保存
merged_output_path = outdir / f"cropped_merged_{pdf_path.stem}.pdf" # 選択したファイル名を含める
with open(merged_output_path, "wb") as output_file:
    merged_writer.write(output_file)

print(f"Done. Merged file saved to: {merged_output_path}")