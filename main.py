from datetime import date
import pandas as pd

# 先做基础的图书信息管理 怎删改查
class BookManagement:
    def __init__(self):
        try:
            self.bookinfo = pd.read_csv('BookInfo.csv', dtype={"图书编号": str})
            self.borrowrecord = pd.read_csv(
                'BorrowRecord.csv', dtype={"图书编号": str, "借阅编号": str}
            )
        except FileNotFoundError as e:
            raise RuntimeError(f"初始化失败，找不到数据文件: {e}") from e
        except pd.errors.EmptyDataError as e:
            raise RuntimeError(f"初始化失败，数据文件为空: {e}") from e
        except Exception as e:
            raise RuntimeError(f"初始化失败: {e}") from e


    # 公用保存csv函数
    def save_all(self):
        self.bookinfo.to_csv("BookInfo.csv", index=False, encoding="utf-8-sig")
        self.borrowrecord.to_csv("BorrowRecord.csv", index=False, encoding="utf-8-sig")
        return True,'保存成功'


    def add_book(self, book_info):    #新增
        if not isinstance(book_info, dict):
            return False, "图书信息要用字典传入"

        required = {"图书编号", "书名", "作者", "类别", "总数量", "可借阅数"}
        missing = required - set(book_info.keys()) #用差集找出缺少的字段
        if missing:
            return False, "缺少字段：" + "、".join(map(str, missing))

        # 先取文本字段并去掉空格
        book_id = str(book_info.get("图书编号") or "").strip()
        book_name = str(book_info.get("书名") or "").strip()
        author = str(book_info.get("作者") or "").strip()
        category = str(book_info.get("类别") or "").strip()

        if not book_id or not book_name or not author or not category:
            return False, "字段不能为空"
        # 重复编号校验
        if not self.bookinfo[self.bookinfo["图书编号"] == book_id].empty:
            return False, "图书编号已存在"
        # 数量转换与校验
        try:
            total = int(book_info["总数量"])
            avail = int(book_info["可借阅数"])
        except (TypeError, ValueError):
            return False, "总数量和可借阅数必须是整数"
        if total < 0 or avail < 0:
            return False, "数量必须大于等于 0"
        if avail > total:
            return False, "可借阅数最多等于总数量"

        new_book = pd.DataFrame([{
            "图书编号": book_id,
            "书名": book_name,
            "作者": author,
            "类别": category,
            "总数量": total,
            "可借阅数": avail
        }])
        self.bookinfo = pd.concat([self.bookinfo, new_book], ignore_index=True)
        # 保存并返回结果
        self.save_all()
        return True, "图书新增成功"


    def search_book(self,search_type,keyword):  #公共查找函数，在其他函数里复用
        if search_type=='book_id':
            res=self.bookinfo[self.bookinfo['图书编号']==keyword]
        elif search_type=='book_name':
            res=self.bookinfo[self.bookinfo['书名'] == keyword]
        elif search_type == 'category':
            res = self.bookinfo[self.bookinfo['类别'] == keyword]
        elif search_type=='fuzzy':
            res=self.bookinfo[self.bookinfo["书名"].str.contains(keyword,na=False,case=False)|
            self.bookinfo["作者"].str.contains(keyword,na=False,case=False)|
            self.bookinfo["类别"].str.contains(keyword,na=False,case=False)]
        else:
            print('error')
            res = pd.DataFrame()
        # print(self.bookinfo)
        return res


    def del_book (self,book_id):  #删除
        res=self.search_book('book_id',book_id)
        if res.empty:
            # print('该图书不存在')
            return False,'该图书不存在'
        else:
            # print(f'查找到：\n{res}')
            self.bookinfo=self.bookinfo[self.bookinfo['图书编号']!=book_id]
            # print(self.bookinfo)
            #写回 csv
            self.save_all()
            # print('保存成功')
            return True,'删除成功'


    def update_book(self, book_id, update_type, new_info):  #更新
        res = self.search_book('book_id', book_id)
        if res.empty:
            return False, "该图书不存在"

        # 兼容传入单个值或单元素列表
        if isinstance(new_info, (list, tuple)):
            if len(new_info) != 1:
                return False, "每次只接受一项数据"
            new_value = new_info[0]
        else:
            new_value = new_info

        field_map = {
            "book_name": "书名",
            "author": "作者",
            "category": "类别",
            "total": "总数量",
            "avail": "可借阅数",
        }

        if update_type not in field_map:
            return False, "修改类型不正确"

        column = field_map[update_type]
        mask = self.bookinfo["图书编号"] == book_id

        # 文本字段
        if update_type in ("book_name", "author", "category"):
            new_value = str(new_value).strip()
            if not new_value:
                return False, "修改内容要填写"

            self.bookinfo.loc[mask, column] = new_value
        # 数量字段
        else:
            try:
                new_value = int(new_value)
            except (TypeError, ValueError):
                return False, "数量必须是整数"

            if new_value < 0:
                return False, "数量必须大于等于 0"

            current_total = int(res.iloc[0]["总数量"])
            current_avail = int(res.iloc[0]["可借阅数"])

            if update_type == "total":
                # 修改总数量时，新的总数量至少覆盖当前可借阅数
                if new_value < current_avail:
                    return False, f"总数量至少为当前可借阅数 {current_avail}"
                self.bookinfo.loc[mask, "总数量"] = new_value
            else:  # avail
                # 修改可借阅数时，最多等于当前总数量
                if new_value > current_total:
                    return False, f"可借阅数最多等于总数量 {current_total}"
                self.bookinfo.loc[mask, "可借阅数"] = new_value

        # 所有修改成功后再统一保存
        self.save_all()
        return True, "图书信息修改成功"




class BorrowManagement:
    def __init__(self,book_mgr):
        self.book_mgr=book_mgr  #组合，借阅管理 “持有” 图书管理实例，不是它本身属于图书管理。
        #`BorrowManagement` 不重新加载文件、不继承，它接收外部已经造好的 `BookManagement` 对象，
        # 把它保存起来，再从这个对象拿到两张数据表。
        # self.bookinfo=self.book_mgr.bookinfo
        # self.borrowrecord=self.book_mgr.borrowrecord
        #`BorrowManagement` 不要缓存 `self.bookinfo`、`self.borrowrecord`。
        #每次要用，直接去 book_mgr 拿：否则一旦重新赋值，原来的引用就分家了。导致和BookManagement里看到到不一样


    def add_record (self,book_id,name,borrow_period):   #借书
        book_id,name = book_id.strip(),name.strip()
        if not book_id or not name or not borrow_period:
            return False,'参数不能为空'
        try:
            borrow_period=int(borrow_period)
        except Exception as e:
            return False, "借阅期限数值需为整数"
        search_res=self.book_mgr.search_book('book_id',book_id)

        if borrow_period not in (30, 60):
            return False, '借阅时长错误'
        elif search_res.empty:
            return False,'该图书不存在'
        else:
            # print(f'查找到：\n{search_res}')
            # 取查到的第一本图书,其实好像没必要，后面要做一个统一的检查重复编号
            #前面add时也会做重复校验
            row = search_res.iloc[0]
            avail_count = int(row["可借阅数"])
            if avail_count<=0:
                return False,'库存不足'
            else:
                #收集信息，应加输入校验
                # borrow_period=int(input('借阅期限\n30或60（天）'))
                # name = input('姓名').strip()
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
                # print(search_res,'借阅成功')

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
                #保存csv
                self.book_mgr.save_all()
                # print('保存成功')
                return True,'借阅成功'


    def del_record (self,borrow_id):   #还书
        search_res=self.search_record('borrow_id',borrow_id)
        # print(search_res.loc[0, '是否还书'])
        if search_res.empty:
            return False,'记录不存在'
        else:
            # 使用search_res.loc[0, ...]。只有原索引为0的JY0001恰好能取到；归还
            # JY0002（索引1）或新增的JY0004（索引3）都会报KeyError: 0。应改成search_res.iloc[0]
            if search_res.iloc[0]['是否还书']==False:
                # print(f'查找到：\n{search_res}')
                book_id=search_res.iloc[0]['图书编号']
                self.book_mgr.borrowrecord.loc[self.book_mgr.borrowrecord['借阅编号'] ==borrow_id,'还书时间']=str(date.today())
                self.book_mgr.borrowrecord.loc[self.book_mgr.borrowrecord['借阅编号'] == borrow_id, '是否还书'] = True
                self.book_mgr.bookinfo.loc[self.book_mgr.bookinfo['图书编号'] == book_id,'可借阅数']+=1
                # print('成功')
                # print(self.book_mgr.borrowrecord)
                #写回 csv
                self.book_mgr.save_all()
                return True,'还书成功'
            else:
                return False,'该记录已归还'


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
            # print('error')
            res = pd.DataFrame()
        return res


    def overdue_check(self):
        #计算时间差，pd.to_datetime转为统一类型，.dt.days计算为差的天数
        diff_days=(pd.to_datetime(date.today())-pd.to_datetime(self.book_mgr.borrowrecord['借出时间'])).dt.days
        cond= (diff_days>=self.book_mgr.borrowrecord['借阅期限']) & (self.book_mgr.borrowrecord["是否还书"] == False)
        self.book_mgr.borrowrecord.loc[cond,'是否逾期']= True
        # 保存
        self.book_mgr.save_all()
        # print("逾期检测完成")
        return True,"逾期检测完成"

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


    def list_records(self):    #查看所有借阅记录
        # print(self.book_mgr.borrowrecord)
        res=self.book_mgr.borrowrecord
        return res


    def list_not_returned(self):    #查看当前借阅中的记录
        res=self.search_record("not_return", "")
        return res


