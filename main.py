import pandas as pd

# 先做基础的图书信息管理 怎删改查
class book_management:
    def __init__(self):
        self.bookinfo = pd.read_csv('BookInfo.csv',dtype={"图书编号": str})
        self.borrowrecord = pd.read_csv('BorrowRecord.csv', dtype={"图书编号": str})
            #dtype={"图书编号": str}读取时强制指定这一列是字符串，不让它自动转数字

    def add_book (self):  #新增
        bid = input("图书编号：").strip()
        name = input("书名：").strip()
        author = input("作者：").strip()
        category = input("类别：").strip()
        total= input("总数量").strip()
        avail= input("可借阅数").strip()

        new_book = pd.DataFrame([{
            "图书编号": bid,
            "书名": name,
            "作者": author,
            "类别": category,
            "总数量": total,
            "可借阅数": avail
        }])

        self.bookinfo = pd.concat([self.bookinfo, new_book], ignore_index=True)
        print("图书新增完成")
        print(self.bookinfo)#此处遗留一个问题，新增前应该做判断看是不是已经存在


    def search_book(self,search_type,keyword):  #公共查找函数，在其他函数里复用
        if search_type=='id':
            res=self.bookinfo[self.bookinfo['图书编号']==keyword]
        elif search_type=='name':
            res=self.bookinfo[self.bookinfo['书名'] == keyword]
        elif search_type=='fuzzy':
            res=self.bookinfo[self.bookinfo["书名"].str.contains(keyword,na=False,case=False)|
            self.bookinfo["作者"].str.contains(keyword,na=False,case=False)|
            self.bookinfo["类别"].str.contains(keyword,na=False,case=False)]
        else:
            print('error')
            res = pd.DataFrame()
        # print(self.bookinfo)
        return res


    def del_book (self):  #删除
        bid=input('输入要删除的图书id').strip()
        res=self.search_book('id',bid)
        if res.empty:
            print('该图书不存在')
        else:
            print(f'查找到：\n{res}')
            self.bookinfo=self.bookinfo[self.bookinfo['图书编号']!=bid]
            print('成功')
            print(self.bookinfo)



if __name__ == "__main__":
    mgr = book_management()   # 实例化
    a = mgr.search_book(search_type='id', keyword='001')
    print(a)
    mgr.del_book()
    mgr.add_book()
