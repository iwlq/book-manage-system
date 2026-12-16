from datetime import date
import pandas as pd

# 先做基础的图书信息管理 怎删改查
class BookManagement:
    def __init__(self):
        self.bookinfo = pd.read_csv('BookInfo.csv',dtype={"图书编号": str})
        self.borrowrecord = pd.read_csv('BorrowRecord.csv', dtype={"图书编号": str,"借阅编号": str})
            #dtype={"图书编号": str}读取时强制指定这一列是字符串，不让它自动转数字

    def add_book (self):  #新增
        # 此处遗留一个问题，新增前应该做判断看是不是已经存在
        book_id = input("图书编号：").strip()
        book_name = input("书名：").strip()
        author = input("作者：").strip()
        category = input("类别：").strip()
        total= input("总数量").strip()
        avail= input("可借阅数").strip()

        new_book = pd.DataFrame([{
            "图书编号": book_id,
            "书名": book_name,
            "作者": author,
            "类别": category,
            "总数量": total,
            "可借阅数": avail
        }])

        self.bookinfo = pd.concat([self.bookinfo, new_book], ignore_index=True)
        print("图书新增完成")
        print(self.bookinfo)#测试阶段没有写回 csv


    def search_book(self,search_type,keyword):  #公共查找函数，在其他函数里复用
        if search_type=='book_id':
            res=self.bookinfo[self.bookinfo['图书编号']==keyword]
        elif search_type=='book_name':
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
        book_id=input('输入要删除的图书id').strip()
        res=self.search_book('book_id',book_id)
        if res.empty:
            print('该图书不存在')
        else:
            print(f'查找到：\n{res}')
            self.bookinfo=self.bookinfo[self.bookinfo['图书编号']!=book_id]
            print('成功')
            print(self.bookinfo)#测试阶段没有写回 csv




class BorrowManagement:
    def __init__(self,book_mgr):
        self.book_mgr=book_mgr  #组合，借阅管理 “持有” 图书管理实例，不是它本身属于图书管理。
        #`BorrowManagement` 不重新加载文件、不继承，它接收外部已经造好的 `BookManagement` 对象，
        # 把它保存起来，再从这个对象拿到两张数据表。

        # self.bookinfo=self.book_mgr.bookinfo
        # self.borrowrecord=self.book_mgr.borrowrecord
        #`BorrowManagement` 不要缓存 `self.bookinfo`、`self.borrowrecord`。
        #每次要用，直接去 book_mgr 拿：否则一旦重新赋值，原来的引用就分家了。导致和BookManagement里看到到不一样


    def add_record (self,book_id):   #借书
        search_res=self.book_mgr.search_book('book_id',book_id)
        if search_res.empty:
            print('该图书不存在')
            return
        else:
            print(f'查找到：\n{search_res}')
            # 取查到的第一本图书,其实好像没必要，后面要做一个统一的检查重复编号
            #前面add时也会做重复校验
            row = search_res.iloc[0]
            avail_count = int(row["可借阅数"])
            if avail_count<=0:
                print('库存不足')
                return
            else:
                #收集信息，可以加输入校验
                borrow_period=int(input('借阅期限\n30或60（天）'))
                name = input('姓名').strip()
                book_id = book_id
                book_name = row['书名']
                borrow_date = str(date.today())
                return_time = ''
                is_overdue = False
                is_returned = False

                #修改库存
                #self.bookinfo[self.bookinfo['图书编号']==book_bid]['可借阅数'] -=1
                #这种链式索引 `df[条件]['列']`，pandas 有可能触发 `SettingWithCopyWarning`，修改不一定生效！
                borrow_id=self.next_borrow_id()
                self.book_mgr.bookinfo.loc[self.book_mgr.bookinfo['图书编号'] == book_id, "可借阅数"] = avail_count - 1
                print(search_res,'借阅成功')

                new_record = pd.DataFrame([{
                    '借阅编号': borrow_id,
                    '借阅人': name,
                    '图书编号': book_id,
                    '书名': book_name,
                    '借出时间': borrow_date,
                    '借阅期限': borrow_period,
                    '还书时间': return_time,
                    '是否逾期': is_overdue,
                    '是否还书': is_returned
                }])
                self.book_mgr.borrowrecord = pd.concat([self.book_mgr.borrowrecord, new_record], ignore_index=True)
                #还要加一个保存csv


    def del_record (self,borrow_id):   #还书
        search_res=self.search_record('borrow_id',borrow_id)
        # print(search_res.loc[0, '是否还书'])
        if search_res.empty:
            print('记录不存在')
            return
        else:
            # 使用search_res.loc[0, ...]。只有原索引为0的JY0001恰好能取到；归还
            # JY0002（索引1）或新增的JY0004（索引3）都会报KeyError: 0。应改成search_res.iloc[0]
            if search_res.iloc[0]['是否还书']==False:
                print(f'查找到：\n{search_res}')
                book_id=search_res.iloc[0]['图书编号']
                self.book_mgr.borrowrecord.loc[self.book_mgr.borrowrecord['借阅编号'] ==borrow_id,'还书时间']=str(date.today())
                self.book_mgr.borrowrecord.loc[self.book_mgr.borrowrecord['借阅编号'] == borrow_id, '是否还书'] = True
                self.book_mgr.bookinfo.loc[self.book_mgr.bookinfo['图书编号'] == book_id,'可借阅数']+=1
                print('成功')
                print(self.book_mgr.borrowrecord)#测试阶段没有写回 csv
            else:
                print('该记录已归还')

                return



    def search_record(self,search_type,keyword):  #查询记录
        if search_type=='book_id':
            res=self.book_mgr.borrowrecord[self.book_mgr.borrowrecord['图书编号']==keyword]
        elif search_type=='borrow_id':
            res=self.book_mgr.borrowrecord[self.book_mgr.borrowrecord['借阅编号']==keyword]
        elif search_type=='name':
            res=self.book_mgr.borrowrecord[self.book_mgr.borrowrecord['借阅人']==keyword]
        elif search_type=='book_name':
            res=self.book_mgr.borrowrecord[self.book_mgr.borrowrecord['书名']==keyword]
        elif search_type == 'not_return':
            # 查询所有还没归还的借阅
            res = self.book_mgr.borrowrecord[self.book_mgr.borrowrecord['是否还书'] == False]
        elif search_type == 'overdue':
            # 查询逾期记录
            res = self.book_mgr.borrowrecord[self.book_mgr.borrowrecord['是否逾期'] == True]
        else:
            print('error')
            res = pd.DataFrame()
        return res


    def overdue_check(self):
        #计算时间差，pd.to_datetime转为统一类型，.dt.days计算为差的天数
        diff_days=(pd.to_datetime(date.today())-pd.to_datetime(self.book_mgr.borrowrecord['借出时间'])).dt.days
        cond= (diff_days>=self.book_mgr.borrowrecord['借阅期限']) & (self.book_mgr.borrowrecord["是否还书"] == False)
        self.book_mgr.borrowrecord.loc[cond,'是否逾期']= True
        # 保存

        print("逾期检测完成")

    #给新增的’借阅编号‘字段编号
    def next_borrow_id(self):
        nums = (
            self.book_mgr.borrowrecord["借阅编号"]
            .astype(str)
            .str.extract(r"(\d+)$")[0]
        )
        numeric = pd.to_numeric(nums, errors="coerce").dropna()

        next_num = int(numeric.max()) + 1 if not numeric.empty else 1
        return f"JY{next_num:04d}"

