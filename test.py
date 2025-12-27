import ebooklib
from ebooklib import epub
import os
import re
import json
import datetime

try:
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    print("警告：未安装openpyxl库，无法导出Excel文件。请运行 'pip install openpyxl' 安装。")
    EXCEL_AVAILABLE = False

class AutoEbookCategory:
    def __init__(self):
        """初始化AutoEbookCategory类"""
        self.ebook_path = None
        self.book = None
    
    def open_epub(self, file_path):
        """
        打开epub文件
        :param file_path: epub文件的绝对路径或相对路径
        :return: 是否成功打开
        """
        try:
            # 处理相对路径，转换为绝对路径
            absolute_path = os.path.abspath(file_path)
            if not os.path.exists(absolute_path):
                print(f"错误：文件 {absolute_path} 不存在")
                return False
            
            if not absolute_path.endswith('.epub'):
                print(f"错误：文件 {absolute_path} 不是有效的epub文件")
                return False
            
            self.ebook_path = absolute_path
            self.book = epub.read_epub(absolute_path)
            print(f"成功打开epub文件：{absolute_path}")
            return True
        except Exception as e:
            print(f"打开epub文件时出错：{e}")
            return False
    
    def extract_text(self):
        """
        从epub文件中提取所有文本内容
        :return: 提取的文本内容
        """
        if not self.book:
            print("错误：请先打开一个epub文件")
            return None
        
        text_content = []
        
        try:
            # 遍历epub中的所有项目
            for item in self.book.get_items():
                # 只处理HTML文件
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    content = item.get_content().decode('utf-8')
                    # 使用正则表达式去除HTML标签
                    clean_text = self._remove_html_tags(content)
                    if clean_text:
                        text_content.append(clean_text)
            
            # 将所有文本内容合并
            full_text = '\n\n'.join(text_content)
            return full_text
        except Exception as e:
            print(f"提取文本时出错：{e}")
            return None
    
    def _remove_html_tags(self, text):
        """
        去除HTML标签
        :param text: 包含HTML标签的文本
        :return: 清理后的文本
        """
        # 正则表达式去除HTML标签
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text).strip()
    
    def save_as_txt(self, output_path=None):
        """
        将提取的文本保存为txt文件
        :param output_path: 输出文件路径，默认为与epub文件同目录下的同名txt文件
        :return: 是否成功保存
        """
        text_content = self.extract_text()
        if not text_content:
            return False
        
        try:
            if not output_path:
                # 默认输出路径：与epub文件同目录下的同名txt文件
                base_name = os.path.splitext(self.ebook_path)[0]
                output_path = f"{base_name}.txt"
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text_content)
            
            print(f"文本内容已成功保存到：{os.path.abspath(output_path)}")
            return True
        except Exception as e:
            print(f"保存文本时出错：{e}")
            return False
    
    def process_epub(self, file_path, output_path=None):
        """
        一站式处理epub文件：打开、提取文本、保存为txt
        :param file_path: epub文件路径
        :param output_path: 输出txt文件路径
        :return: 是否成功处理
        """
        if self.open_epub(file_path):
            return self.save_as_txt(output_path)
        return False
    
    def get_file_size(self, file_path):
        """
        获取文件大小（MB）
        :param file_path: 文件路径
        :return: 文件大小（MB）
        """
        try:
            size_bytes = os.path.getsize(file_path)
            return size_bytes / (1024 * 1024)  # 转换为MB
        except Exception as e:
            print(f"获取文件大小出错：{e}")
            return 0
    
    def get_image_count(self, epub_path):
        """
        获取epub文件中的图片数量
        :param epub_path: epub文件路径
        :return: 图片数量，如果失败返回-1
        """
        try:
            if not self.open_epub(epub_path):
                return -1
            
            image_count = 0
            for item in self.book.get_items():
                # 检查是否为图片项
                if item.get_type() in (ebooklib.ITEM_IMAGE, ebooklib.ITEM_COVER_IMAGE):
                    image_count += 1
            
            return image_count
        except Exception as e:
            print(f"统计 {epub_path} 图片数量时出错：{e}")
            return -1
    
    def get_book_word_count(self, epub_path):
        """
        获取epub文件的字数统计
        :param epub_path: epub文件路径
        :return: 字数统计，如果失败返回-1，如果是漫画返回-2或-3
        """
        try:
            # 检查文件大小，如果大于130MB，跳过（可能是漫画）
            file_size_mb = self.get_file_size(epub_path)
            if file_size_mb > 130:
                print(f"跳过大型文件（可能是漫画）：{epub_path} ({file_size_mb:.2f}MB)")
                return -2  # 特殊标记，表示因为文件太大而跳过
            
            # 检查图片数量，如果大于50，跳过（可能是漫画）
            image_count = self.get_image_count(epub_path)
            if image_count > 50:
                print(f"跳过图片密集文件（可能是漫画）：{epub_path} ({image_count}张图片)")
                return -3  # 特殊标记，表示因为图片太多而跳过
            
            if self.open_epub(epub_path):
                text = self.extract_text()
                if text:
                    # 简单统计字数，去除空白字符
                    clean_text = ''.join(text.split())
                    return len(clean_text)
            return -1
        except Exception as e:
            print(f"统计 {epub_path} 字数时出错：{e}")
            return -1
    
    def scan_ebook_directory(self, root_path):
        """
        扫描电子书目录，统计每个系列的书籍数量和每本书的字数
        支持处理epub子目录，跳过大型文件（>130MB）和图片密集文件（>50张图片）
        :param root_path: 根目录路径
        :return: 统计结果列表
        """
        try:
            # 检查根目录是否存在
            root_path = os.path.abspath(root_path)
            if not os.path.exists(root_path):
                print(f"错误：目录 {root_path} 不存在")
                return []
            
            if not os.path.isdir(root_path):
                print(f"错误：{root_path} 不是有效的目录")
                return []
            
            results = []
            # 遍历根目录下的所有子文件夹（系列）
            for series_name in os.listdir(root_path):
                series_path = os.path.join(root_path, series_name)
                
                # 只处理文件夹
                if not os.path.isdir(series_path):
                    continue
                
                series_info = {
                    'series_name': series_name,
                    'book_count': 0,
                    'total_word_count': 0,
                    'skipped_books': 0,
                    'skipped_by_size': 0,
                    'skipped_by_images': 0,
                    'books': []
                }
                
                # 检查是否有epub子目录
                epub_subdir = os.path.join(series_path, 'epub')
                scan_path = epub_subdir if os.path.exists(epub_subdir) and os.path.isdir(epub_subdir) else series_path
                
                print(f"扫描系列：{series_name} (扫描路径：{scan_path})")
                
                # 遍历扫描路径下的所有epub文件
                for file_name in os.listdir(scan_path):
                    file_path = os.path.join(scan_path, file_name)
                    
                    # 如果是文件夹，跳过
                    if os.path.isdir(file_path):
                        continue
                    
                    # 只处理epub文件
                    if file_name.lower().endswith('.epub'):
                        word_count = self.get_book_word_count(file_path)
                        
                        # 根据返回值处理不同情况
                        if word_count == -2:
                            # 文件太大，跳过
                            series_info['skipped_books'] += 1
                            series_info['skipped_by_size'] += 1
                            series_info['books'].append({
                                'book_name': file_name,
                                'word_count': word_count,
                                'status': 'skipped_large_file'
                            })
                        elif word_count == -3:
                            # 图片太多，跳过
                            series_info['skipped_books'] += 1
                            series_info['skipped_by_images'] += 1
                            series_info['books'].append({
                                'book_name': file_name,
                                'word_count': word_count,
                                'status': 'skipped_image_dense'
                            })
                        elif word_count >= 0:
                            # 成功统计字数
                            series_info['book_count'] += 1
                            series_info['total_word_count'] += word_count
                            series_info['books'].append({
                                'book_name': file_name,
                                'word_count': word_count,
                                'status': 'success'
                            })
                        else:
                            # 统计失败
                            series_info['books'].append({
                                'book_name': file_name,
                                'word_count': word_count,
                                'status': 'failed'
                            })
                
                # 添加系列总字数信息
                series_info['avg_word_count'] = series_info['total_word_count'] // series_info['book_count'] if series_info['book_count'] > 0 else 0
                
                # 如果系列中有epub文件（包括成功统计和跳过的），添加到结果中
                if series_info['books']:
                    results.append(series_info)
            
            return results
        except Exception as e:
            print(f"扫描目录时出错：{e}")
            return []
    
    def print_scan_results(self, results):
        """
        打印扫描结果
        :param results: 扫描结果列表
        """
        if not results:
            print("未找到任何epub文件")
            return
        
        print("电子书系列统计结果：")
        print("=" * 100)
        
        # 总体统计
        total_series = len(results)
        total_books = sum(series['book_count'] for series in results)
        total_word_count = sum(series['total_word_count'] for series in results)
        total_skipped = sum(series['skipped_books'] for series in results)
        total_skipped_by_size = sum(series['skipped_by_size'] for series in results)
        total_skipped_by_images = sum(series['skipped_by_images'] for series in results)
        
        print(f"总系列数：{total_series}")
        print(f"总书籍数：{total_books}")
        print(f"总字数：{total_word_count:,} 字")
        print(f"跳过的漫画文件数：{total_skipped}")
        print(f"  - 因文件过大跳过：{total_skipped_by_size}")
        print(f"  - 因图片过多跳过：{total_skipped_by_images}")
        print("=" * 100)
        
        # 详细统计每个系列
        for series in results:
            print(f"系列：{series['series_name']}")
            print(f"书籍数量：{series['book_count']}")
            print(f"系列总字数：{series['total_word_count']:,} 字")
            print(f"平均每本书字数：{series['avg_word_count']:,} 字")
            print(f"跳过的漫画文件：{series['skipped_books']}")
            print(f"  - 因文件过大跳过：{series['skipped_by_size']}")
            print(f"  - 因图片过多跳过：{series['skipped_by_images']}")
            print("书籍详情：")
            for book in series['books']:
                status_text = ""
                if book['status'] == 'skipped_large_file':
                    status_text = " (跳过 - 文件过大，可能是漫画)"
                elif book['status'] == 'skipped_image_dense':
                    status_text = " (跳过 - 图片过多，可能是漫画)"
                elif book['status'] == 'failed':
                    status_text = " (统计失败)"
                
                print(f"  - {book['book_name']}: {book['word_count'] if book['word_count'] >= 0 else 'N/A'} 字{status_text}")
            print("=" * 100)
    
    def export_to_excel(self, results, output_path=None):
        """
        将扫描结果导出为Excel文件
        :param results: 扫描结果列表
        :param output_path: 输出文件路径，默认为当前目录下的时间戳命名文件
        :return: 是否成功导出
        """
        if not EXCEL_AVAILABLE:
            print("无法导出Excel文件，因为未安装openpyxl库。")
            return False
        
        if not results:
            print("没有扫描结果可导出")
            return False
        
        try:
            # 设置输出路径
            if not output_path:
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = os.path.join(os.getcwd(), f"ebook_statistics_{timestamp}.xlsx")
            
            # 创建工作簿和工作表
            wb = openpyxl.Workbook()
            
            # 系列汇总表
            summary_sheet = wb.active
            summary_sheet.title = "系列汇总"
            
            # 设置汇总表标题行
            summary_sheet.append(["序号", "系列名称", "书籍数量", "总字数", "平均每本书字数", "跳过的漫画文件", "因文件过大跳过", "因图片过多跳过"])
            
            # 填充汇总表数据
            for idx, series in enumerate(results, 1):
                summary_sheet.append([
                    idx,
                    series['series_name'],
                    series['book_count'],
                    series['total_word_count'],
                    series['avg_word_count'],
                    series['skipped_books'],
                    series['skipped_by_size'],
                    series['skipped_by_images']
                ])
            
            # 调整汇总表列宽
            for column in summary_sheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                summary_sheet.column_dimensions[column_letter].width = adjusted_width
            
            # 书籍详情表
            detail_sheet = wb.create_sheet(title="书籍详情")
            
            # 设置详情表标题行
            detail_sheet.append(["序号", "系列名称", "书籍名称", "字数统计", "状态"])
            
            # 填充详情表数据
            detail_idx = 1
            for series in results:
                for book in series['books']:
                    status_text = "成功"
                    if book['status'] == 'skipped_large_file':
                        status_text = "跳过 - 文件过大"
                    elif book['status'] == 'skipped_image_dense':
                        status_text = "跳过 - 图片过多"
                    elif book['status'] == 'failed':
                        status_text = "统计失败"
                    
                    detail_sheet.append([
                        detail_idx,
                        series['series_name'],
                        book['book_name'],
                        book['word_count'] if book['word_count'] >= 0 else "N/A",
                        status_text
                    ])
                    detail_idx += 1
            
            # 调整详情表列宽
            for column in detail_sheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                detail_sheet.column_dimensions[column_letter].width = adjusted_width
            
            # 保存Excel文件
            wb.save(output_path)
            print(f"扫描结果已成功导出到Excel文件：{os.path.abspath(output_path)}")
            return True
        except Exception as e:
            print(f"导出Excel文件时出错：{e}")
            return False

# 示例用法
if __name__ == "__main__":
    # 创建实例
    ebook_manager = AutoEbookCategory()
    
    # 提示用户输入电子书根目录路径
    root_dir = input("请输入电子书根目录路径：")
    
    # 扫描目录
    results = ebook_manager.scan_ebook_directory(root_dir)
    
    # 打印结果
    ebook_manager.print_scan_results(results)
    
    # 提示是否导出到Excel
    if results and EXCEL_AVAILABLE:
        export_excel = input("是否将扫描结果导出为Excel文件？(y/n): ").lower() == 'y'
        if export_excel:
            ebook_manager.export_to_excel(results)
    elif results and not EXCEL_AVAILABLE:
        print("提示：安装openpyxl库后可将结果导出为Excel文件。运行命令：pip install openpyxl")