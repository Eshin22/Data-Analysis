import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sqlalchemy import create_engine
import os

# Connect to database
try:
    engine = create_engine('postgresql+psycopg2://postgres:postgres@localhost:5432/Data Analysis Project')
    df = pd.read_sql("SELECT amount, category, extract(dow from transaction_date) as dow FROM bronze.transactions", engine)
except Exception as e:
    print("Database not available yet. Using synthetic data for model training.")
    # Fallback to simulated data if run locally without DB
    df = pd.DataFrame({
        'amount': np.random.uniform(10, 1000, 1000),
        'category': np.random.choice(['Dining', 'Groceries', 'Utilities', 'Entertainment'], 1000),
        'dow': np.random.randint(0, 7, 1000)
    })

# Feature engineering
encoder = LabelEncoder()
df['category_encoded'] = encoder.fit_transform(df['category'])

X = df[['category_encoded', 'dow']].values
y = df['amount'].values

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# PyTorch Tensors
X_train_t = torch.FloatTensor(X_train)
y_train_t = torch.FloatTensor(y_train).view(-1, 1)

# Define PyTorch Regression Model
class SpendingPredictor(nn.Module):
    def __init__(self, input_dim):
        super(SpendingPredictor, self).__init__()
        self.fc1 = nn.Linear(input_dim, 16)
        self.fc2 = nn.Linear(16, 8)
        self.fc3 = nn.Linear(8, 1)
        self.relu = nn.ReLU()

    def forward(self, x):
        out = self.relu(self.fc1(x))
        out = self.relu(self.fc2(out))
        out = self.fc3(out)
        return out

model = SpendingPredictor(X_train.shape[1])
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

# Training loop
epochs = 100
for epoch in range(epochs):
    outputs = model(X_train_t)
    loss = criterion(outputs, y_train_t)
    
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    
    if (epoch+1) % 20 == 0:
        print(f'Epoch [{epoch+1}/{epochs}], Loss: {loss.item():.4f}')

print("Model training complete. Ready for inference!")
