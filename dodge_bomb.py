import os
import sys
import random
import time
import math
import pygame as pg

# ゲーム画面のサイズ
WIDTH, HEIGHT = 1100, 650 

# 矢印キーと移動量の対応関係
DELTA = {
    pg.K_UP: (0,-5),
    pg.K_DOWN: (0,5),
    pg.K_LEFT: (-5,0),
    pg.K_RIGHT: (5,0),
}

# 画像ファイルを読み込むために作業ディレクトリを変更
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内にあるか判定する関数
    引数：こうかとんRectまたは爆弾Rect
    戻り値：横方向と縦方向の判定結果
    画面内ならTrue、画面外ならFalse
    """
    yoko, tate = True, True

    # 横方向の画面外判定
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False

    # 縦方向の画面外判定
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False

    return yoko, tate

def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する関数
    引数：スクリーンSurface
    戻り値：なし
    """
    # 背景を暗くするための半透明画像を生成
    black_img = pg.Surface((WIDTH, HEIGHT))
    black_img.fill((0, 0, 0))
    black_img.set_alpha(200)

    # ゲームオーバーの文字を画面中央に配置
    font = pg.font.Font(None, 80)
    txt = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))

    # 文字の左右にこうかとんを配置
    kk_img = pg.image.load("fig/8.png")
    kk_rct1 = kk_img.get_rect(
        center=(WIDTH // 2 - 250, HEIGHT // 2)
    )
    kk_rct2 = kk_img.get_rect(
        center=(WIDTH // 2 + 250, HEIGHT // 2)
    )

    # ゲームオーバー画面の描画
    screen.blit(black_img, (0, 0))
    screen.blit(txt, txt_rct)
    screen.blit(kk_img, kk_rct1)
    screen.blit(kk_img, kk_rct2)

    pg.display.update()
    time.sleep(5)

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    10段階の爆弾Surfaceと加速倍率を生成する関数
    引数：なし
    戻り値：爆弾Surfaceのリストと加速倍率のリスト
    """
    bb_imgs = []

    # 半径10-100pxの爆弾画像を10段階生成
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(
            bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r
        )

        # 爆弾画像の黒い背景を透過する
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    # 爆弾の成長段階に対応する加速倍率
    bb_accs = [a for a in range(1, 11)]

    return bb_imgs, bb_accs

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動方向に対応したこうかとん画像を生成する関数
    引数：なし
    戻り値：移動量タプルと画像Surfaceの辞書
    """
    img = pg.image.load("fig/3.png")

    # 右方向に移動するための左右反転画像を生成
    flip_img = pg.transform.flip(img, True, False)

    # 停止状態と8方向の移動を対応する画像を生成
    kk_imgs = {
        (0, 0): pg.transform.rotozoom(img, 0, 0.9),
        (-5, 0): pg.transform.rotozoom(img, 0, 0.9),
        (-5, -5): pg.transform.rotozoom(img, -45, 0.9),
        (0, -5): pg.transform.rotozoom(img, -90, 0.9),
        (5, -5): pg.transform.rotozoom(flip_img, 45, 0.9),
        (5, 0): pg.transform.rotozoom(flip_img, 0, 0.9),
        (5, 5): pg.transform.rotozoom(flip_img, -45, 0.9),
        (0, 5): pg.transform.rotozoom(img, 90, 0.9),
        (-5, 5): pg.transform.rotozoom(img, 45, 0.9),
    }

    return kk_imgs

def calc_orientation(
        org: pg.Rect,
        dst: pg.Rect,
        current_xy: tuple[float, float]
) -> tuple[float, float]:
    """
    爆弾がこうかとんに向かう移動方向を計算する関数
    引数1：爆弾Rect
    引数2：こうかとんRect
    引数3：現在の速度ベクトル
    戻り値：計算後の速度ベクトル
    """
    # 爆弾とこうかとんの中心座標の差を求める
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery

    # 2点の距離を計算
    distance = math.sqrt(dx ** 2 + dy ** 2)

    # 距離が300px未満の場合は現在の移動方向維持　(300にした意図は難易度を調整するため)
    if distance < 300:
        return current_xy

    # 速度ベクトルの大きさを√50に統一
    vx = dx / distance * math.sqrt(50)
    vy = dy / distance * math.sqrt(50)

    return vx, vy

def main():
    """
    ゲームの初期化とメインループを実行する関数
    引数：なし
    戻り値：なし
    """
    # ゲーム画面と背景画像の設定
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとんの画像と初期位置の設定    
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾の画像とランダムな初期位置の設定
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0] 

    bb_rct = bb_img.get_rect()
    bb_rct.center = (
        random.randint(10, WIDTH - 10),
        random.randint(10, HEIGHT - 10)
    )

    # 爆弾の初期速度とフレーム数の設定
    vx, vy = 5, 5
    clock = pg.time.Clock()
    tmr = 0
    while True:
        # ウィンドウが閉じられた場合はゲーム終了
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 

        # 押下キーに応じたこうかとんの移動量を計算
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        if key_lst[pg.K_UP]:
            sum_mv[1] -= 5
        if key_lst[pg.K_DOWN]:
            sum_mv[1] += 5
        if key_lst[pg.K_LEFT]:
            sum_mv[0] -= 5
        if key_lst[pg.K_RIGHT]:
            sum_mv[0] += 5

        # 移動方向に応じた画像の切替    
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct = kk_img.get_rect(center=kk_rct.center)
        kk_rct.move_ip(sum_mv)

        # こうかとんが画面外に出た場合は移動を取り消す
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])

        screen.blit(kk_img, kk_rct)

        # 500フレームごとに爆弾を拡大
        level = min(tmr // 500, 9)
        bb_img = bb_imgs[level]

        # 爆弾の拡大前の中心座標を維持する
        bb_rct = bb_img.get_rect(center=bb_rct.center)

        # こうかとんへの追従方向を計算
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))

        # 成長段階に応じて爆弾を加速
        avx = vx * bb_accs[level]
        avy = vy * bb_accs[level]

        bb_rct.move_ip(avx, avy)

        # 画面端に到達した場合は爆弾の速度を反転
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx = -vx
        if not tate:
            vy = -vy

        # 爆弾が画面外にはみ出さないように補正
        bb_rct.clamp_ip(screen.get_rect())
        screen.blit(bb_img, bb_rct)

        # 衝突時にゲームオーバー画面を表示
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        # 画面を更新し、フレームレートを50FPSに制限
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
