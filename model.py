import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
FEATURE_COLS=["log_return","volatility_20d","ma_20","ma_50","rsi_14","high_low_range"]
TARGET_COL="log_return"
LOOKBACK=20
EPOCHS=50
BATCH_SIZE=32
class LSTMModel(nn.Module):
 def __init__(self,input_size,hidden_size=64,dropout=0.2):
  super().__init__()
  self.lstm=nn.LSTM(input_size,hidden_size,batch_first=True)
  self.dropout=nn.Dropout(dropout)
  self.fc1=nn.Linear(hidden_size,32)
  self.relu=nn.ReLU()
  self.fc2=nn.Linear(32,1)
 def forward(self,x):
  out,_=self.lstm(x)
  out=self.dropout(out[:,-1,:])
  out=self.relu(self.fc1(out))
  return self.fc2(out).squeeze()
class TrainingHistory:
 def __init__(self):
  self.history={"loss":[],"val_loss":[]}
def prepare_sequences(df):
 scaler=MinMaxScaler()
 scaled=scaler.fit_transform(df[FEATURE_COLS].values)
 X,y=[],[]
 for i in range(LOOKBACK,len(scaled)):
  X.append(scaled[i-LOOKBACK:i])
  y.append(df[TARGET_COL].iloc[i])
 return np.array(X),np.array(y),scaler
def train_model(df):
 print("[model] Preparing sequences ...")
 X,y,scaler=prepare_sequences(df)
 X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,shuffle=False)
 Xt=torch.tensor(X_train,dtype=torch.float32)
 yt=torch.tensor(y_train,dtype=torch.float32)
 Xv=torch.tensor(X_test,dtype=torch.float32)
 yv=torch.tensor(y_test,dtype=torch.float32)
 loader=DataLoader(TensorDataset(Xt,yt),batch_size=BATCH_SIZE,shuffle=False)
 model=LSTMModel(input_size=len(FEATURE_COLS))
 opt=torch.optim.Adam(model.parameters(),lr=1e-3)
 loss_fn=nn.MSELoss()
 history=TrainingHistory()
 best=float("inf")
 pat=0
 best_state=None
 print("[model] Training LSTM ...")
 for epoch in range(EPOCHS):
  model.train()
  tl=[]
  for xb,yb in loader:
   opt.zero_grad()
   p=model(xb)
   l=loss_fn(p,yb)
   l.backward()
   opt.step()
   tl.append(l.item())
  model.eval()
  with torch.no_grad():
   vl=loss_fn(model(Xv),yv).item()
  tm=np.mean(tl)
  history.history["loss"].append(tm)
  history.history["val_loss"].append(vl)
  print(f"  Epoch {epoch+1}/{EPOCHS} loss:{tm:.6f} val:{vl:.6f}")
  if vl<best:
   best=vl
   best_state=model.state_dict()
   pat=0
  else:
   pat+=1
   if pat>=8:
    print("[model] Early stopping")
    break
 if best_state:
  model.load_state_dict(best_state)
 return model,scaler,history,(X_test,y_test)
