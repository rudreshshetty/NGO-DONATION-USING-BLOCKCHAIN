# NGO Donation Tracker

A transparent donation tracking system using MongoDB, Flask, Ethereum, and Coinbase Wallet.

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | HTML, CSS, JavaScript |
| Backend | Flask (Python) |
| Database | MongoDB |
| Database GUI | MongoDB Compass |
| Blockchain | Ethereum |
| Wallet | Coinbase Wallet |
| Smart Contract | Solidity |

## Project Structure

```
ngo-tracker/
├── app.py                    # Flask main application
├── config.py                 # Configuration settings
├── database.py               # MongoDB connection
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables
├── templates/
│   ├── index.html           # Home page
│   └── dashboard.html       # Dashboard page
├── static/
│   ├── style.css            # Styling
│   └── script.js            # Client-side logic
├── uploads/                 # Uploaded bills and documents
├── smart_contract/
│   └── DonationTracker.sol  # Ethereum smart contract
├── blockchain/
│   └── web3_utils.py        # Web3/Ethereum utilities
└── README.md
```

## MongoDB Collections

### 1. users Collection
```json
{
  "name": "Sharath",
  "email": "sharath@gmail.com",
  "password": "hashed_password",
  "role": "donor",
  "wallet_address": "0x123...",
  "created_at": "2026-05-11T00:00:00Z"
}
```

### 2. ngos Collection
```json
{
  "ngo_name": "Helping Hands",
  "description": "Food donation NGO",
  "verified": true,
  "created_at": "2026-05-11T00:00:00Z"
}
```

### 3. donations Collection
```json
{
  "donor_id": "user_id",
  "ngo_id": "ngo_id",
  "amount": 5000,
  "transaction_hash": "0xabc123",
  "status": "completed",
  "created_at": "2026-05-11T00:00:00Z"
}
```

### 4. expenditures Collection
```json
{
  "donation_id": "donation_id",
  "purpose": "Food Purchase",
  "bill_file": "bill1.pdf",
  "created_at": "2026-05-11T00:00:00Z"
}
```

## Setup Instructions

### 1. Install MongoDB

- Download [MongoDB Community Server](https://www.mongodb.com/try/download/community)
- Install and start MongoDB service

### 2. Install MongoDB Compass (GUI)

- Download [MongoDB Compass](https://www.mongodb.com/products/compass)
- Use it to visualize your database

### 3. Clone/Setup Project

```bash
cd c:\Users\Admin\Desktop\NGO donation
```

### 4. Create Python Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Edit `.env` file:

```
FLASK_ENV=development
SECRET_KEY=your-secret-key
MONGODB_URI=mongodb://localhost:27017/
MONGODB_DB=ngo_tracker
WEB3_PROVIDER=http://localhost:8545
ETHEREUM_NETWORK=sepolia
```

### 7. Run Flask Application

```bash
python app.py
```

Visit: `http://localhost:5000`

## API Endpoints

### Users
- `POST /api/users` - Create user
- `GET /api/users/<user_id>` - Get user details

### NGOs
- `POST /api/ngos` - Create NGO
- `GET /api/ngos` - Get all NGOs

### Donations
- `POST /api/donations` - Create donation
- `GET /api/donations/<donation_id>` - Get donation details

## How Blockchain Integration Works

1. **User Makes Donation** → Coinbase Wallet creates Ethereum transaction
2. **Transaction Hash Generated** → Store in MongoDB
3. **Blockchain Verification** → Smart contract records donation
4. **Transparency Achieved** → Users can verify transactions

## Smart Contract Deployment

### Deploy on Sepolia Testnet

```bash
# Using Remix IDE:
# 1. Go to https://remix.ethereum.org
# 2. Create DonationTracker.sol
# 3. Compile and deploy to Sepolia
# 4. Copy contract address
```

## Next Steps

1. ✅ Setup Flask + MongoDB
2. ⏳ Deploy Smart Contract to Sepolia Testnet
3. ⏳ Integrate Coinbase Wallet
4. ⏳ Add file upload for bills (PDF support)
5. ⏳ Add authentication

## Important Notes

- **Never hardcode private keys** in production
- **Hash passwords** before storing in MongoDB
- **Use environment variables** for sensitive data
- **Test on Sepolia testnet** before mainnet

## Contact

For questions or issues, please contact the development team.

---

**Last Updated:** May 11, 2026
