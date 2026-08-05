# Simple 2048 RL

**為了理解 reinforcement learning，我把 2048 當成環境，手寫 DQN、experience replay 與 epsilon-greedy 決策。**

> A small, executable DQN experiment built to study state encoding, reward design, replay memory, and the gap between “runs” and “learns reliably.”

![Actual Pygame board rendered during verification](assets/game-board-actual.png)

## 資料流

![DQN learning loop](assets/learning-loop.png)

| 部件 | 實作 |
|---|---|
| State | 4×4 grid 展平為 16 維；非零 tile 使用 `log2` 編碼。 |
| Action | `UP / DOWN / LEFT / RIGHT` 四個離散動作。 |
| Policy | epsilon-greedy；從探索逐步轉向 model action。 |
| Replay | `deque(maxlen=10000)` 儲存 transition，隨機抽 batch。 |
| Update | Bellman target + MSE loss + Adam。 |
| UI | Pygame 動畫棋盤，`A` 切換 AI 控制。 |

## 核心程式

| DQN 與 state encoding | Replay buffer training |
|---|---|
| ![DQN code](assets/dqn-code.png) | ![Training code](assets/training-code.png) |

## 技術決策，與我學到的事

1. **Tile 值不適合直接當輸入。** 2、4、8、16 的距離會快速放大，所以改用 `log2(tile)` 表示層級。
2. **無效動作需要成本。** 當 move 無法改變棋盤，reward 為 -10，避免 agent 一直重複無效輸入。
3. **程式能跑不等於學得好。** 沒有收斂曲線、多次 seed 實驗與 baseline，就不能宣稱 model 能穩定解出 2048。
4. **執行警告也是錯誤證據。** PR98 重測時發現 `np.where` 仍會計算 `log2(0)`，已改成 masked encoding 並重測。

## 狀態與限制

- 狀態：可執行學習實驗。
- 已驗證：Pygame render、棋盤移動、16D state、DQN forward output 4 actions。
- 未完成：target network、Double DQN、訓練指標記錄、固定 seed 比較。
- 不宣稱：尚未量測的收斂速度、平均分數或 2048 達成率。

## 執行

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python 2048.py
```

Python 3.8+；主要依賴 PyTorch、NumPy、Pygame。
