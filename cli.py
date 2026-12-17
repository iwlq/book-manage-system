from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent

from main import BookManagement, BorrowManagement
from statistic_analysis import StatisticAnalysis
from user_management import UserManager


ROLE_NAMES = {
    "admin": "管理员",
    "user": "普通用户",
}


def report(ok, message):
    """统一显示业务方法的返回结果。"""
    prefix = "成功" if ok else "失败"
    print(f"{prefix}：{message}")


def show_table(df, empty_message="没有记录"):
    """显示 DataFrame，隐藏 CSV 中的 Unnamed 索引列。"""
    if df is None or df.empty:
        print(empty_message)
        return

    display_df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed:")]
    print(display_df.to_string(index=False))


def has_active_loan(bm, book_id):
    """检查某本图书是否还有未归还的借阅记录。"""
    records = bm.borrowrecord
    if records.empty:
        return False

    active = records[
        (records["图书编号"] == book_id) &
        (records["是否还书"] == False)
    ]
    return not active.empty


def own_records(bm, username):
    """只保留当前登录用户的借阅记录。"""
    records = bm.borrowrecord
    return records[records["借阅人"] == username]


# ---------------------- 图书操作 ----------------------

def add_book_action(bm):
    book_info = {
        "图书编号": input("图书编号：").strip(),
        "书名": input("书名：").strip(),
        "作者": input("作者：").strip(),
        "类别": input("类别：").strip(),
        "总数量": input("总数量：").strip(),
        "可借阅数": input("可借阅数：").strip(),
    }
    ok, msg = bm.add_book(book_info)
    report(ok, msg)


def delete_book_action(bm):
    book_id = input("要删除的图书编号：").strip()
    if not book_id:
        print("图书编号要填写")
        return

    # 界面层保护：还有未归还记录时，先提示归还。
    if has_active_loan(bm, book_id):
        print("该图书还有未归还记录，请先归还后再删除")
        return

    ok, msg = bm.del_book(book_id)
    report(ok, msg)


def update_book_action(bm):
    book_id = input("要修改的图书编号：").strip()
    if not book_id:
        print("图书编号要填写")
        return

    current = bm.search_book("book_id", book_id)
    if current.empty:
        print("该图书不存在")
        return

    print("当前图书信息：")
    show_table(current)

    print("1. 书名  2. 作者  3. 类别  4. 总数量  5. 可借阅数")
    field_choice = input("选择要修改的项目：").strip()
    field_map = {
        "1": "book_name",
        "2": "author",
        "3": "category",
        "4": "total",
        "5": "avail",
    }

    if field_choice not in field_map:
        print("修改项目编号无效")
        return

    new_value = input("新值：").strip()
    ok, msg = bm.update_book(book_id, field_map[field_choice], new_value)
    report(ok, msg)


def query_book_action(bm):
    print("1. 按图书编号  2. 按书名  3. 按类别  4. 模糊查询")
    search_choice = input("查询方式：").strip()
    search_map = {
        "1": "book_id",
        "2": "book_name",
        "3": "category",
        "4": "fuzzy",
    }

    if search_choice not in search_map:
        print("查询方式编号无效")
        return

    search_type = search_map[search_choice]

    if search_type == "category":
        categories = sorted(bm.bookinfo["类别"].dropna().unique().tolist())
        if categories:
            print("已有类别：" + "、".join(map(str, categories)))

    keyword = input("关键词：").strip()
    if not keyword:
        print("关键词要填写")
        return

    result = bm.search_book(search_type, keyword)
    show_table(result, "没有找到符合条件的图书")


def show_all_books_action(bm):
    show_table(bm.bookinfo, "暂无图书")


def book_admin_menu(bm):
    while True:
        print("\n--- 图书管理 ---")
        print("1. 新增图书")
        print("2. 删除图书")
        print("3. 修改图书")
        print("4. 查询图书")
        print("5. 显示全部图书")
        print("0. 返回")

        choice = input("请选择：").strip()

        if choice == "1":
            add_book_action(bm)
        elif choice == "2":
            delete_book_action(bm)
        elif choice == "3":
            update_book_action(bm)
        elif choice == "4":
            query_book_action(bm)
        elif choice == "5":
            show_all_books_action(bm)
        elif choice == "0":
            return
        else:
            print("无效选择，请重新输入")


def book_user_menu(bm):
    while True:
        print("\n--- 图书查询 ---")
        print("1. 查询图书")
        print("2. 显示全部图书")
        print("0. 返回")

        choice = input("请选择：").strip()

        if choice == "1":
            query_book_action(bm)
        elif choice == "2":
            show_all_books_action(bm)
        elif choice == "0":
            return
        else:
            print("无效选择，请重新输入")


# ---------------------- 借阅操作 ----------------------

def borrow_action(bm, br, fixed_name=None):
    book_id = input("图书编号：").strip()

    if fixed_name is None:
        name = input("借阅人姓名：").strip()
    else:
        name = fixed_name
        print(f"借阅人：{name}")

    period = input("借阅期限（30或60天）：").strip()
    ok, msg = br.add_record(book_id, name, period)
    report(ok, msg)


def return_action(br, username=None, is_admin=False):
    borrow_id = input("借阅编号：").strip()
    if not borrow_id:
        print("借阅编号要填写")
        return

    record = br.search_record("borrow_id", borrow_id)
    if record.empty:
        print("记录不存在")
        return

    if not is_admin and record.iloc[0]["借阅人"] != username:
        print("只能归还自己的借阅记录")
        return

    ok, msg = br.del_record(borrow_id)
    report(ok, msg)


def borrow_admin_menu(bm, br):
    while True:
        print("\n--- 借阅管理 ---")
        print("1. 借书")
        print("2. 还书")
        print("3. 按借阅编号查询")
        print("4. 按图书编号查询")
        print("5. 按借阅人查询")
        print("6. 查看当前未归还")
        print("7. 查看历史记录")
        print("8. 查看全部借阅记录")
        print("0. 返回")

        choice = input("请选择：").strip()

        if choice == "1":
            borrow_action(bm, br)

        elif choice == "2":
            return_action(br, is_admin=True)

        elif choice == "3":
            borrow_id = input("借阅编号：").strip()
            if not borrow_id:
                print("借阅编号要填写")
                continue
            show_table(
                br.search_record("borrow_id", borrow_id),
                "没有找到对应的借阅记录"
            )

        elif choice == "4":
            book_id = input("图书编号：").strip()
            if not book_id:
                print("图书编号要填写")
                continue
            show_table(
                br.search_record("book_id", book_id),
                "没有找到对应的借阅记录"
            )

        elif choice == "5":
            name = input("借阅人姓名：").strip()
            if not name:
                print("借阅人姓名要填写")
                continue
            show_table(
                br.search_record("name", name),
                "没有找到该借阅人的记录"
            )

        elif choice == "6":
            show_table(br.list_not_returned(), "当前没有未归还的借阅记录")

        elif choice == "7":
            history = bm.borrowrecord[bm.borrowrecord["是否还书"] == True]
            show_table(history, "暂无历史借阅记录")

        elif choice == "8":
            show_table(br.list_records(), "暂无借阅记录")

        elif choice == "0":
            return

        else:
            print("无效选择，请重新输入")


def borrow_user_menu(bm, br, username):
    while True:
        print(f"\n--- 我的借阅（{username}） ---")
        print("1. 借书")
        print("2. 还书")
        print("3. 按借阅编号查询")
        print("4. 按图书编号查询")
        print("5. 查看当前未归还")
        print("6. 查看历史记录")
        print("0. 返回")

        choice = input("请选择：").strip()

        if choice == "1":
            borrow_action(bm, br, fixed_name=username)

        elif choice == "2":
            return_action(br, username=username, is_admin=False)

        elif choice == "3":
            borrow_id = input("借阅编号：").strip()
            if not borrow_id:
                print("借阅编号要填写")
                continue
            result = br.search_record("borrow_id", borrow_id)
            result = result[result["借阅人"] == username]
            show_table(result, "没有找到对应的借阅记录")

        elif choice == "4":
            book_id = input("图书编号：").strip()
            if not book_id:
                print("图书编号要填写")
                continue
            result = br.search_record("book_id", book_id)
            result = result[result["借阅人"] == username]
            show_table(result, "没有找到对应的借阅记录")

        elif choice == "5":
            records = own_records(bm, username)
            active = records[records["是否还书"] == False]
            show_table(active, "当前没有未归还的借阅记录")

        elif choice == "6":
            records = own_records(bm, username)
            history = records[records["是否还书"] == True]
            show_table(history, "暂无历史借阅记录")

        elif choice == "0":
            return

        else:
            print("无效选择，请重新输入")


# ---------------------- 统计操作 ----------------------

def show_book_counts(stat):
    total, available = stat.book_count()
    print(f"图书总数量：{int(total)}")
    print(f"可借阅总数量：{int(available)}")


def show_ranking(stat):
    ranking = stat.borrow_statistic()
    if ranking.empty:
        print("暂无借阅记录")
        return

    ranking = ranking.copy()
    ranking["书名"] = ranking["书名"].fillna("（图书已删除）")
    show_table(ranking.head(10), "暂无借阅记录")


def stat_admin_menu(bm, br, stat):
    while True:
        print("\n--- 查询与统计 ---")
        print("1. 图书总量与可借数量")
        print("2. 借阅记录总数")
        print("3. 借阅排行榜（前10）")
        print("4. 当前未归还数量")
        print("5. 逾期检测")
        print("6. 查看逾期记录")
        print("0. 返回")

        choice = input("请选择：").strip()

        if choice == "1":
            show_book_counts(stat)

        elif choice == "2":
            print(f"借阅记录总数：{int(stat.record_count())}")

        elif choice == "3":
            show_ranking(stat)

        elif choice == "4":
            print(f"当前未归还数量：{len(br.list_not_returned())}")

        elif choice == "5":
            ok, msg = br.overdue_check()
            report(ok, msg)
            overdue = br.search_record("overdue", "")
            print(f"当前逾期记录数：{len(overdue)}")

        elif choice == "6":
            show_table(br.search_record("overdue", ""), "暂无逾期记录")

        elif choice == "0":
            return

        else:
            print("无效选择，请重新输入")


def stat_user_menu(bm, br, stat, username):
    while True:
        print("\n--- 查询与统计 ---")
        print("1. 图书总量与可借数量")
        print("2. 借阅记录总数")
        print("3. 借阅排行榜（前10）")
        print("4. 我的未归还数量")
        print("5. 我的逾期记录")
        print("0. 返回")

        choice = input("请选择：").strip()

        if choice == "1":
            show_book_counts(stat)

        elif choice == "2":
            print(f"借阅记录总数：{int(stat.record_count())}")

        elif choice == "3":
            show_ranking(stat)

        elif choice == "4":
            records = own_records(bm, username)
            active = records[records["是否还书"] == False]
            print(f"我的未归还数量：{len(active)}")

        elif choice == "5":
            records = own_records(bm, username)
            overdue = records[records["是否逾期"] == True]
            show_table(overdue, "暂无我的逾期记录")

        elif choice == "0":
            return

        else:
            print("无效选择，请重新输入")


# ---------------------- 用户管理 ----------------------

def user_admin_menu(um, bm):
    while True:
        print("\n--- 用户管理 ---")
        print("1. 新增用户")
        print("2. 查看全部用户")
        print("3. 修改密码")
        print("4. 删除用户")
        print("0. 返回")

        choice = input("请选择：").strip()

        if choice == "1":
            username = input("用户名：").strip()
            password = input("密码：")
            confirm = input("确认密码：")

            if password != confirm:
                print("两次输入的密码不一致")
                continue

            print("1. 管理员  2. 普通用户")
            role_choice = input("角色：").strip()
            role_map = {"1": "admin", "2": "user"}

            if role_choice not in role_map:
                print("角色选择无效")
                continue

            ok, msg = um.add_user(username, password, role_map[role_choice])
            report(ok, msg)

        elif choice == "2":
            users = um.users[["用户名", "角色"]].copy()
            users["角色"] = users["角色"].map(ROLE_NAMES).fillna(users["角色"])
            show_table(users, "暂无用户")

        elif choice == "3":
            username = input("要修改密码的用户名：").strip()
            password = input("新密码：")
            confirm = input("确认新密码：")

            if password != confirm:
                print("两次输入的密码不一致")
                continue

            ok, msg = um.change_password(username, password)
            report(ok, msg)

        elif choice == "4":
            username = input("要删除的用户名：").strip()
            if not username:
                print("用户名要填写")
                continue

            if um.users[um.users["用户名"] == username].empty:
                print("用户不存在")
                continue

            records = bm.borrowrecord
            active = records[
                (records["借阅人"] == username) &
                (records["是否还书"] == False)
            ]
            if not active.empty:
                print("该用户还有未归还的借阅记录，请先归还后再删除")
                continue

            confirm = input(f"确认删除用户“{username}”？(y/N)：").strip().lower()
            if confirm not in ("y", "yes"):
                print("已取消删除")
                continue

            ok, msg = um.delete_user(username)
            report(ok, msg)

        elif choice == "0":
            return

        else:
            print("无效选择，请重新输入")


def login(um):
    for _ in range(3):
        username = input("用户名：").strip()
        password = input("密码：")

        user = um.login(username, password)
        if user is not None:
            role_name = ROLE_NAMES.get(user["角色"], user["角色"])
            print(f"登录成功，当前用户：{user['用户名']}（{role_name}）")
            return user

        print("用户名或密码错误")

    print("登录失败次数过多")
    return None


def main():
    # 从其他工作目录启动 cli.py 时，也能找到项目目录里的 CSV。
    os.chdir(BASE_DIR)

    try:
        bm = BookManagement()
    except RuntimeError as exc:
        print(exc)
        return

    try:
        um = UserManager()
    except Exception as exc:
        print(f"用户数据初始化失败：{exc}")
        return

    br = BorrowManagement(bm)
    stat = StatisticAnalysis(bm)

    print("========== 图书借阅管理系统 ==========")
    user = login(um)
    if user is None:
        return

    username = user["用户名"]
    role = user["角色"]
    role_name = ROLE_NAMES.get(role, role)

    while True:
        print(f"\n当前用户：{username}（{role_name}）")
        print("========== 图书借阅管理系统 ==========")
        if role == "admin":
            print("1. 图书管理")
            print("2. 借阅管理")
            print("3. 查询与统计")
            print("4. 用户管理")
            print("0. 退出")
        else:
            print("1. 图书查询")
            print("2. 借阅管理")
            print("3. 查询与统计")
            print("0. 退出")

        choice = input("请选择：").strip()

        if choice == "1":
            if role == "admin":
                book_admin_menu(bm)
            else:
                book_user_menu(bm)

        elif choice == "2":
            if role == "admin":
                borrow_admin_menu(bm, br)
            else:
                borrow_user_menu(bm, br, username)

        elif choice == "3":
            if role == "admin":
                stat_admin_menu(bm, br, stat)
            else:
                stat_user_menu(bm, br, stat, username)

        elif choice == "4":
            if role == "admin":
                user_admin_menu(um, bm)
            else:
                print("当前账号没有该操作权限")

        elif choice == "0":
            print("已退出图书借阅管理系统")
            break

        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n已退出图书借阅管理系统")
