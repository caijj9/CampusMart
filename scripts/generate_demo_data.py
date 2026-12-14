"""Generate fictional CampusMart fixtures. Writes SQL files only; never connects to MySQL."""

import argparse
import random
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path


CATALOG = [
    ("机械键盘", 48, 230, "宿舍桌上用的，按键都试过，键帽擦过了"),
    ("无线鼠标", 19, 89, "接收器在电池仓，滚轮和左右键正常"),
    ("头戴式耳机", 29, 159, "耳罩有轻微使用痕迹，听歌和网课都没问题"),
    ("USB-C 扩展坞", 25, 95, "课上投屏用过，HDMI 和 USB 口都测过"),
    ("桌面显示器", 139, 469, "正常亮屏，附电源线，校内当面验屏"),
    ("游戏手柄", 39, 160, "摇杆和扳机正常，支持当面连电脑试"),
    ("高等数学教材", 8, 29, "例题有少量铅笔笔记，书页齐全"),
    ("英语考试资料", 7, 38, "部分题目做过，答案册和听力材料还在"),
    ("Java 程序设计教材", 12, 45, "随课用了一学期，代码例题都完整"),
    ("线性代数教材", 6, 25, "前几章有划线，后面基本没写"),
    ("经济学教材", 9, 36, "上学期选修用的，有几张复习便签"),
    ("小说读物", 8, 45, "书角有点磨，内页干净，没有缺页"),
    ("宿舍 LED 台灯", 15, 62, "亮度可调，放书桌不占地方，附电源线"),
    ("折叠晾衣架", 12, 46, "宿舍阳台用过，能折起来，杆子没有变形"),
    ("桌面小风扇", 13, 48, "档位都正常，扇叶清洁过，宿舍用够了"),
    ("透明收纳箱", 9, 38, "放过文具杂物，盖子卡扣正常"),
    ("不锈钢保温杯", 14, 58, "杯盖密封正常，内壁洗净，可现场看"),
    ("折叠床上桌", 15, 55, "边角有一点磕碰，桌腿能正常折叠"),
    ("室内外篮球", 22, 85, "平时在校篮球场打，纹路还行，不漏气"),
    ("羽毛球拍", 29, 128, "拍线和拍框正常，握把缠带有使用痕迹"),
    ("瑜伽垫", 12, 49, "社团课用过几次，收卷后方便带走"),
    ("健身哑铃", 35, 135, "宿舍练力量用，比较沉，建议自提"),
    ("校园通勤自行车", 110, 399, "校内骑行正常，刹车可现场试"),
    ("登山杖", 16, 70, "上次徒步用过，卡扣完好，能收缩"),
    ("帆布手提袋", 9, 36, "上课装过书，已洗过，底角有轻微磨损"),
    ("双肩电脑包", 28, 119, "拉链正常，里面有隔层，适合日常通勤"),
    ("休闲运动鞋", 29, 149, "鞋底正常磨损，想看鞋标尺码可以当面核对"),
    ("抓绒外套", 32, 125, "洗净后收在柜子里，适合换季，细节当面看"),
    ("便携雨衣", 10, 45, "用过一两次，折叠收纳方便"),
    ("斜挎小包", 12, 55, "背带可调，拉链顺滑，装手机和校园卡正好"),
    ("拼图套装", 12, 55, "拼过一次后重新装袋，外盒有轻微压痕"),
    ("木吉他", 99, 339, "社团练习用过，弦还能用，校内可以试弹"),
    ("水彩绘画用品", 18, 95, "选修课用的，常用色有消耗，盒子齐全"),
    ("桌面绿植盆栽", 6, 32, "窗台养的，带盆自提，最近光照挺好"),
    ("便携折叠伞", 8, 36, "开合正常，伞面有一点使用痕迹"),
    ("宿舍桌游", 16, 76, "配件清点过，规则说明在盒里"),
]
CATEGORIES = ["数码电子", "图书教材", "生活用品", "运动户外", "服饰鞋包", "其他"]
CAMPUSES = ["东校区", "南校区", "北校区"]
MEETUPS = {
    "东校区": ["图书馆南门", "东区一食堂门口", "东区宿舍楼下"],
    "南校区": ["南区教学楼大厅", "南区快递站旁", "南门便利店门口"],
    "北校区": ["北区体育馆入口", "北区二食堂门口", "北区宿舍门卫旁"],
}
PREF = ["宿舍搬家转", "校内自提", "闲置转让", "换新出", "整理宿舍出", "", "", ""]
POST = ["可当面看", "周末可取", "工作日傍晚", "价格可聊", "", "", "", ""]
CONDITIONS = ["没正式用过，拆开检查过。", "用得不多，外观比较干净。", "正常使用，有轻微痕迹。", "有明显使用痕迹，介意可现场看。"]
REVIEWS = [
    (5, "约在食堂门口，时间很准，东西和描述一致。"),
    (5, "当面看过就拿走了，沟通挺顺利。"),
    (5, "价格合适，还特意等我下课再拿。"),
    (5, "交接很方便，实际比照片里还干净一些。"),
    (5, "物品正常，取货地点发得很清楚。"),
    (4, "有一点正常使用痕迹，整体不错。"),
    (4, "等了一会儿才碰面，东西本身没有问题。"),
    (4, "外观比预想旧一些，价格可以接受。"),
    (3, "能正常用，磨损比预期稍明显。"),
    (5, None),
]


def identifier(name):
    return chr(96) + name + chr(96)


def literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, (int, Decimal)):
        return str(value)
    if isinstance(value, datetime):
        value = value.strftime("%Y-%m-%d %H:%M:%S")
    return "CONVERT(0x" + str(value).encode("utf-8").hex() + " USING utf8mb4)" if value else "''"


def insert(table, columns, records):
    keys = ", ".join(map(identifier, columns))
    for offset in range(0, len(records), 100):
        batch = records[offset:offset + 100]
        yield f"INSERT INTO {identifier(table)} ({keys}) VALUES\n" + ",\n".join(
            "(" + ", ".join(map(literal, row)) + ")" for row in batch
        ) + ";"


def generate(args):
    rng = random.Random(61037)
    now = datetime.now().replace(microsecond=0)
    base = args.id_floor
    # IDs stay above the old user's range so an old JWT cannot identify a new user.
    accounts = [
        ("demo_buyer", "南区的阿禾", "南校区", "USER"),
        ("demo_seller", "东区周同学", "东校区", "USER"),
        ("demo_admin", "校园平台管理员", "东校区", "ADMIN"),
    ]
    family = "陈林王张李赵周吴杨郑刘黄宋徐何孙高罗谢唐许沈方韩顾叶夏梁江杜郭卢"
    alias = ["阿禾", "小满", "阿泽", "小鱼", "念念", "阿宁", "小舟", "麦麦", "小北", "石头", "桃子", "南风", "木木", "小周", "小鹿", "西柚", "一帆", "青柠", "小宋", "小白"]
    for i in range(3, 1200):
        campus = rng.choices(CAMPUSES, [48, 33, 19])[0]
        nickname = rng.choice([
            rng.choice(family) + "同学", rng.choice(alias),
            campus[:1] + "区" + rng.choice(alias), rng.choice(family) + rng.choice("明雨安亦沐宁然晓言文青妍"),
            rng.choice(alias) + "的闲置",
        ])
        accounts.append((f"campus_{24000+i}", nickname, campus, "USER"))

    users, registered, campus_by_id, enabled = [], {}, {}, []
    for idx, (username, nickname, campus, role) in enumerate(accounts, 1):
        uid = base + idx
        created = now - timedelta(days=rng.randint(240, 730), minutes=rng.randrange(1440))
        status = 0 if idx > 3 and rng.random() < .007 else 1
        users.append((uid, username, args.demo_hash if idx <= 3 else args.synthetic_hash,
                      nickname, campus, status, role, 0, created, created))
        registered[uid], campus_by_id[uid] = created, campus
        if status and role != "ADMIN":
            enabled.append(uid)
    buyer, seller = base + 1, base + 2
    pool = rng.sample([u for u in enabled if u not in (buyer, seller)], 420)
    sellers = pool + [seller] * 7
    photos = {
        i: [f.name for f in sorted(args.assets.glob(f"*-{i + 1:02d}.jpg"))]
        for i in range(len(CATALOG))
    }
    if any(not variants for variants in photos.values()):
        raise ValueError("Every catalog entry needs at least one matching photo.")
    products = []
    distinct_first = list(range(36))
    rng.shuffle(distinct_first)
    for i in range(960):
        pid = base + i + 1
        t = distinct_first[i] if i < 36 else rng.choices(range(36), [8]*6+[7]*6+[5]*6+[3]*6+[3]*6+[2]*6)[0]
        label, lo, hi, note = CATALOG[t]
        owner = seller if i in (0, 4, 12, 51, 68, 101, 122) else rng.choice(sellers)
        condition = rng.choices([1, 2, 3, 4], [7, 28, 49, 16])[0]
        price = Decimal(rng.randint(lo, hi))
        if rng.random() < .12:
            price += Decimal(rng.choice([".50", ".90", ".99"]))
        if i < 36:
            created = now - timedelta(minutes=30 + i * 19)
        else:
            days = min(195, int(rng.expovariate(1 / 45))) + 1
            created = now - timedelta(days=days, minutes=rng.randrange(1440))
        prefix = rng.choice(PREF)
        suffix = rng.choice(POST)
        title = " · ".join(filter(None, [label, rng.choice([prefix, "", ""]), suffix]))
        description = note + "。" + CONDITIONS[condition - 1] + " " + rng.choice([
            f"可在{rng.choice(MEETUPS[campus_by_id[owner]])}碰面。",
            "最近整理宿舍想腾点空间，有需要可以约时间。",
            "周中晚上或周末有空，校内当面交接。",
            "价格标的是自提价，先看合适再决定。",
            "这周还能约，课间可能回复慢一点。",
        ])
        variants = photos[t]
        count = 2 if len(variants) > 1 and rng.random() < .15 else 1
        images = ",".join(f"/upload/product/{args.asset_dir}/{f}" for f in rng.sample(variants, count))
        if i >= 36 and rng.random() < .055:
            images = None
        status = 1 if i < 36 else rng.choices([0, 1, 3], [8, 91, 1])[0]
        updated = created if status == 1 else min(now, created + timedelta(days=rng.randint(0, 9), hours=1))
        reason = rng.choice(["请补充实物照片后再发布", "商品描述与分类不符", "重复发布相同物品"]) if status == 3 else None
        views = int(rng.triangular(1, 210, 18) * (1 if i >= 36 else .35))
        products.append([pid, title, description, price, condition, t // 6 + 1, owner, status,
                         created, updated, images, 0, reason, updated if reason else None, views])

    orders, reviews = [], []
    historic = [p for p in products[36:] if p[7] == 1 and p[8] < now - timedelta(days=4)]
    featured = [p for p in historic if p[6] == seller][:8]
    others = [p for p in historic if p not in featured]
    trade = featured + rng.sample(others, 320 - len(featured))
    cancel_candidates = [p for p in historic if p not in trade]
    for idx, p in enumerate(trade + rng.sample(cancel_candidates, 60), 1):
        status = 3 if idx <= 275 else 2 if idx <= 300 else 1 if idx <= 320 else 4
        bid = buyer if idx % 13 == 0 or idx <= len(featured) else rng.choice(enabled)
        while bid == p[6]:
            bid = rng.choice(enabled)
        earliest = max(p[8] + timedelta(minutes=10), registered[bid])
        if status in (1, 2):
            created = max(earliest, now - timedelta(hours=rng.randint(2, 46)))
            updated = min(now - timedelta(minutes=2), created + timedelta(minutes=rng.randint(10, 70)))
        else:
            latest = now - timedelta(days=2)
            created = earliest + (latest - earliest) * rng.random()
            updated = min(now - timedelta(hours=1), created + timedelta(hours=rng.randint(1, 28)))
        oid = base + idx
        number = created.strftime("%Y%m%d%H%M%S") + f"{idx:04d}"
        orders.append((oid, number, bid, p[6], p[0], p[1], p[10], p[3], status, created, updated))
        if status != 4:
            p[7], p[9], p[11] = 2, created, 1
        if status == 3 and rng.random() < .82:
            rating, content = rng.choice(REVIEWS)
            review_time = min(now, updated + timedelta(hours=rng.randint(1, 32)))
            reviews.append((base + len(reviews) + 1, oid, bid, p[6], rating, content, review_time, review_time))

    favorites, used = [], set()
    weights = [max(1, p[14]) * (2 if p[7] == 1 else 1) for p in products]
    for p in products[:12]:
        if p[6] != buyer:
            used.add((buyer, p[0]))
            t = min(now, p[8] + timedelta(minutes=10))
            favorites.append((base + len(favorites) + 1, buyer, p[0], t, t))
    while len(favorites) < 1800:
        p = rng.choices(products, weights)[0]
        uid = rng.choice(enabled)
        if uid == p[6] or (uid, p[0]) in used:
            continue
        used.add((uid, p[0]))
        earliest = max(p[8], registered[uid])
        t = earliest + (now - earliest) * rng.random()
        favorites.append((base + len(favorites) + 1, uid, p[0], t, t))

    categories = [(i, name, i if i < 6 else 99, now - timedelta(days=800), now - timedelta(days=800))
                  for i, name in enumerate(CATEGORIES, 1)]
    tables = [
        ("category", "id name sort create_time update_time", categories),
        ("user", "id username password nickname campus status role token_version create_time update_time", users),
        ("product", "id title description price condition_level category_id seller_id status create_time update_time images version offline_reason offline_time view_count", products),
        ("orders", "id order_no buyer_id seller_id product_id product_title product_images amount status create_time update_time", orders),
        ("favorite", "id user_id product_id create_time update_time", favorites),
        ("review", "id order_id buyer_id seller_id rating content create_time update_time", reviews),
    ]
    with args.output.open("w", encoding="utf-8", newline="\n") as file:
        file.write("SET NAMES utf8mb4;\nSTART TRANSACTION;\n")
        if args.replace:
            for table, _, _ in reversed(tables):
                file.write("DELETE FROM " + identifier(table) + ";\n")
        for table, columns, records in tables:
            for statement in insert(table, columns.split(), records):
                file.write(statement + "\n")
        file.write("COMMIT;\n")
    print({table: len(records) for table, _, records in tables})
    print("product status", dict(Counter(p[7] for p in products)))
    print("order status", dict(Counter(o[8] for o in orders)))
    print("unique photos", sum(map(len, photos.values())), "listings with photos", sum(bool(p[10]) for p in products))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--asset-dir", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--id-floor", type=int, required=True)
    parser.add_argument("--replace", action="store_true", help="Include transactional DELETE statements.")
    parser.add_argument("--hash-file", type=Path, required=True, help="File containing two BCrypt hashes.")
    args = parser.parse_args()
    args.demo_hash, args.synthetic_hash = args.hash_file.read_text(encoding="utf-8-sig").splitlines()
    if not all(h.startswith(("$2a$", "$2b$", "$2y$")) and len(h) == 60 for h in (args.demo_hash, args.synthetic_hash)):
        parser.error("Expected two valid BCrypt hash strings.")
    generate(args)
