# 演習教材

演習で使う教材です。ROS 2 Jazzyと移動ロボットシミュレータMVSimを使います。
基準環境はWindows 11、WSL2、Ubuntu 24.04です。

## 取得とセットアップ

Ubuntuのターミナルで実行します。詳しい手順は、授業で配る第1回の手順書にあります。

```bash
cd ~
git clone https://github.com/sgm-k/course-autonomous-robotics-student-2026.git autonomous-robotics-student
cd autonomous-robotics-student
./scripts/install.sh
./scripts/doctor.sh
./scripts/build.sh
```

`install.sh`はROS 2、MVSim、RViz2、SLAM Toolbox、Nav2を導入します。初回は時間が
かかるため、電源とネットワークを確保してください。

## フォルダの中身

| フォルダ | 中身 |
|---|---|
| `scripts/` | インストール、診断、ビルド、起動のコマンド |
| `ros2_ws/` | 授業用のROS 2パッケージ（ワールド、起動ファイル、設定） |
| `examples/` | 演習で使うプログラムの例（回ごと） |
| `maps/` | 予備の地図（第6回の地図がうまく作れなかったときに使う） |

配布されたファイルは書き換えないでください。自分のコードは、ホームフォルダに作る
自分のワークスペース `~/ros2_ws` に置きます（作り方は第4回の手順書にあります）。
`examples/` のファイルは、`~/ros2_ws` にコピーしてから使います。

## シミュレーションの起動

```bash
./scripts/run_demo.sh
```

MVSimとRViz2の画面が開きます。ロボットはMVSimの画面でキーボードを使って動かします。
MVSimの画面を1回クリックして選んでから、次のキーを押してください。
MVSimの画面を選んでいないと、キーを押しても動きません。

| キー | 動き |
|---|---|
| `W` | 前に進む速さを上げる（1回押すごとに0.1 m/s） |
| `S` | 前に進む速さを下げる（下げ続けると後ろに進む） |
| `A` | 左に回る速さを上げる |
| `D` | 右に回る速さを上げる |
| スペース | 止まる |

押した回数だけ速くなり、指を離しても走り続けます。止めるときはスペースを押します。
このキー操作はMVSimの中で直接ロボットを動かすもので、ROS 2の`/cmd_vel`は使いません。

## 軽量モード

MVSimの画面を表示せず、RViz2だけを使用します（この場合、上のキー操作は使えません）。

```bash
source scripts/env.sh
ros2 launch course_robot course.launch.py headless:=true
```

GUIをすべて無効にする場合は次のようにします。

```bash
ros2 launch course_robot course.launch.py \
  headless:=true use_rviz:=false
```

## SLAM・自己位置推定・Nav2

第6回以降は次の起動ファイルを使います。地図は第6回で `~/maps/week06` に保存したものです。
地図がうまく作れなかったときは、予備の地図 `maps/course_map.yaml` を使えます。

```bash
# 地図づくり（SLAM）
ros2 launch course_robot slam.launch.py

# 地図の上での自己位置推定（AMCL）
ros2 launch course_robot localization.launch.py map:=$HOME/maps/week06.yaml

# ナビゲーション（Nav2）
ros2 launch course_robot navigation.launch.py map:=$HOME/maps/week06.yaml
```

MVSimはシミュレータの時刻を`/clock`にpublishします。上の起動ファイルでは、SLAM・AMCL・Nav2・RViz2を`use_sim_time: true`にして、この時刻に合わせています。

## 更新

教材を更新したときは授業で案内します。案内があったら次を実行してください。

```bash
cd ~/autonomous-robotics-student
git pull
./scripts/build.sh
```

配布されたファイルを書き換えていると、`git pull`が失敗することがあります。

## ライセンス

BSD 3-Clause License（[LICENSE](LICENSE)）です。
Nav2から取り込んだ設定ファイルについては[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)を参照してください。
