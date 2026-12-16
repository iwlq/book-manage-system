import pandas as pd
import main

class StatisticAnalysis:
    def __init__(self, book_mgr):
        self.book_mgr = book_mgr

    def borrow_statistic(self):   #排行榜
        # 统计每本图书借阅次数
        cnt_series = self.book_mgr.borrowrecord.groupby("图书编号").size().reset_index(name="借阅次数")
        # 和图书信息表合并，拿到书名
        result = pd.merge(cnt_series, self.book_mgr.bookinfo[["图书编号", "书名"]], on="图书编号", how="left")
        # 调换顺序：书名放前面，借阅次数在后.并进行排序
        result = result[["图书编号", "书名", "借阅次数"]].sort_values('借阅次数',ascending=False)
        return result

    def book_count(self):
        #统计总数量
        total=self.book_mgr.bookinfo['总数量'].sum()
        #可借阅数
        avail_total=self.book_mgr.bookinfo['可借阅数'].sum()
        return total, avail_total

    def record_count(self):
        #统计共借阅过多少次
        total=self.book_mgr.borrowrecord['借阅编号'].count()
        return total


a = main.BookManagement()
b = StatisticAnalysis(a)
print(b.borrow_statistic())