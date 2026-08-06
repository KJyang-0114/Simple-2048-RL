# Simple 2048 RL

以 2048 作為 reinforcement-learning environment，實作 DQN、experience replay 與 epsilon-greedy policy。

![2048 game board](assets/game-board-actual.png)

## 學習流程

![DQN learning loop](assets/learning-loop.png)

| 部件 | 實作 |
|---|---|
| State | 4×4 grid 展平為 16 維，非零 tile 使用 `log2` 編碼 |
| Action | `UP`、`DOWN`、`LEFT`、`RIGHT` |
| Policy | Epsilon-greedy |
| Replay | `deque(maxlen=10000)` 與隨機 batch |
| Update | Bellman target、MSE loss、Adam |
| UI | Pygame 棋盤，按 `A` 切換 AI 控制 |

## 核心程式

| DQN 與 state encoding | Replay buffer training |
|---|---|
| ![DQN code](assets/dqn-code.png) | ![Training code](assets/training-code.png) |

## 實作重點

### State encoding

Tile 數值呈指數成長。使用 `log2(tile)` 表示層級，並以 mask 避免對空格計算 `log2(0)`。

### Reward

有效移動依分數變化取得 reward；無效移動給予 -10，降低重複無效 action 的機率。

### Replay training

Transition 先存入 replay buffer，再隨機抽樣 batch。更新時依 Bellman equation 計算 target Q value。

## 執行

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python 2048.py
```

## 限制

- 尚未加入 target network 與 Double DQN。
- 尚未記錄多組 seed、收斂曲線與 baseline。
- 訓練結果會受初始化、探索率與執行時間影響。

