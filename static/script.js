// Web3 and MetaMask integration
let web3;
let userAccount;
let currentFiatOrder = null;
let selectedCheckoutMethod = 'UPI';
const TARGET_CHAIN_ID = '0xaa36a7'; // Sepolia testnet
const SEPOLIA_NETWORK = {
    chainId: TARGET_CHAIN_ID,
    chainName: 'Sepolia',
    nativeCurrency: { name: 'Sepolia Ether', symbol: 'ETH', decimals: 18 },
    rpcUrls: ['https://rpc.sepolia.org'],
    blockExplorerUrls: ['https://sepolia.etherscan.io'],
};

function getEthereumProvider() {
    if (typeof window.ethereum === 'undefined') {
        return null;
    }

    if (Array.isArray(window.ethereum.providers)) {
        return window.ethereum.providers.find(provider => provider.isMetaMask) || window.ethereum.providers[0];
    }

    if (window.ethereum.isMetaMask) {
        return window.ethereum;
    }

    return window.ethereum;
}

async function switchToSepolia(provider) {
    if (!provider || !provider.request) return false;

    try {
        const currentChainId = await provider.request({ method: 'eth_chainId' });
        if (currentChainId === TARGET_CHAIN_ID) {
            return true;
        }

        await provider.request({
            method: 'wallet_switchEthereumChain',
            params: [{ chainId: TARGET_CHAIN_ID }],
        });
        return true;
    } catch (error) {
        console.warn('Switch to Sepolia failed:', error);
        if (error.code === 4902) {
            try {
                await provider.request({
                    method: 'wallet_addEthereumChain',
                    params: [SEPOLIA_NETWORK],
                });
                return true;
            } catch (addError) {
                console.error('Failed to add Sepolia chain:', addError);
            }
        }
        alert('Please switch your wallet network to Sepolia testnet and try again.');
        return false;
    }
}

async function connectWallet() {
    const provider = getEthereumProvider();
    if (!provider) {
        alert('MetaMask is not installed or is disabled. Please install/enable MetaMask to continue.');
        return false;
    }

    try {
        const accounts = provider.request
            ? await provider.request({ method: 'eth_requestAccounts' })
            : provider.enable
                ? await provider.enable()
                : [];

        if (!accounts || accounts.length === 0) {
            throw new Error('No wallet accounts were returned. Please allow wallet access.');
        }

        const switched = await switchToSepolia(provider);
        if (!switched) {
            return false;
        }

        web3 = new Web3(provider);
        userAccount = accounts[0];
        updateWalletInfo();
        console.log('Connected account:', userAccount);
        return true;
    } catch (error) {
        console.error('Error connecting wallet:', error);
        const message = error?.message || error;
        if (message.toString().toLowerCase().includes('user rejected')) {
            alert('Wallet connection was rejected. Please allow access to continue.');
        } else {
            alert('Failed to connect wallet. Please try again or check your wallet provider.');
        }
        return false;
    }
}

function updateWalletInfo(text) {
    const walletInfo = document.getElementById('wallet-info');
    if (!walletInfo) return;
    if (text) {
        walletInfo.textContent = text;
        return;
    }
    if (userAccount) {
        walletInfo.textContent = userAccount.substring(0, 6) + '...' + userAccount.substring(38);
    }
}

function getSelectedNGOWallet() {
    const select = document.getElementById('ngo_id');
    if (!select) return '';
    const selected = select.selectedOptions[0];
    return selected ? selected.dataset.wallet : '';
}

function updateDonationInfo() {
    const walletInfo = document.getElementById('selectedNgoWalletInfo');
    const paymentMethod = document.getElementById('payment_method');
    const amountInput = document.getElementById('amount');
    const amountLabel = document.getElementById('amountLabel');
    const paymentHint = document.getElementById('paymentHint');
    const fiatFlowCard = document.getElementById('fiatFlowCard');
    const select = document.getElementById('ngo_id');

    if (walletInfo && select) {
        const selected = select.selectedOptions[0];
        walletInfo.textContent = selected && selected.dataset.wallet ? selected.dataset.wallet : 'Not set';
    }

    if (!paymentMethod || !amountInput || !amountLabel || !paymentHint) return;

    if (paymentMethod.value === 'Ethereum') {
        amountLabel.textContent = 'Amount (ETH)';
        amountInput.placeholder = 'Example: 0.01';
        paymentHint.textContent = 'Enter Sepolia ETH. MetaMask will ask you to review and approve the exact amount, recipient wallet, and network fee.';
        if (fiatFlowCard) fiatFlowCard.style.display = 'none';
    } else {
        amountLabel.textContent = 'Amount (INR)';
        amountInput.placeholder = 'Example: 1000';
        paymentHint.textContent = 'Enter the donation amount in Indian Rupees for UPI/Card. A fiat payment order will be created before checkout opens.';
        if (fiatFlowCard) fiatFlowCard.style.display = 'block';
    }
}

function setGatewayStatus(step) {
    const checkoutStatus = document.getElementById('gatewayStatusCheckout');
    const verifyStatus = document.getElementById('gatewayStatusVerify');
    if (!checkoutStatus || !verifyStatus) return;

    checkoutStatus.classList.toggle('is-active', step >= 2);
    verifyStatus.classList.toggle('is-active', step >= 3);
}

function updateGatewayMethodButtons(method) {
    document.querySelectorAll('.gateway-method').forEach(button => {
        button.classList.toggle('active', button.dataset.checkoutMethod === method);
    });
}

function updateGatewayPillButtons(method) {
    document.querySelectorAll('.gateway-pill').forEach(button => {
        button.classList.toggle('active', button.dataset.checkoutMethod === method);
    });
}

function openFiatGatewayModal(order) {
    const modal = document.getElementById('fiatGatewayModal');
    if (!modal) return;

    currentFiatOrder = order;
    selectedCheckoutMethod = 'UPI';
    updateGatewayMethodButtons(selectedCheckoutMethod);
    updateGatewayPillButtons(selectedCheckoutMethod);
    setGatewayStatus(2);

    const successPanel = document.getElementById('gatewaySuccessPanel');
    if (successPanel) successPanel.hidden = true;

    const completeBtn = document.getElementById('completeFiatPaymentBtn');
    if (completeBtn) {
        completeBtn.disabled = false;
        completeBtn.textContent = 'Complete UPI/Card Payment';
    }

    const summaryNgo = document.getElementById('fiatSummaryNgo');
    const summaryAmount = document.getElementById('fiatSummaryAmount');
    const summaryOrder = document.getElementById('fiatSummaryOrder');
    if (summaryNgo) summaryNgo.textContent = order.ngo_name;
    if (summaryAmount) summaryAmount.textContent = `INR ${Number(order.amount).toFixed(2)}`;
    if (summaryOrder) summaryOrder.textContent = order.order_id;

    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
}

function closeFiatGatewayModal() {
    const modal = document.getElementById('fiatGatewayModal');
    if (!modal) return;
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
}

async function readJsonResponse(response) {
    const contentType = response.headers.get('content-type') || '';
    const bodyText = await response.text();

    if (!contentType.includes('application/json')) {
        if (response.status === 401 || response.status === 403 || bodyText.includes('<!DOCTYPE html')) {
            throw new Error('The server returned an HTML page instead of payment data. Please refresh the dashboard and sign in again, then retry.');
        }
        throw new Error('The payment service returned an unexpected response. Please try again.');
    }

    try {
        return JSON.parse(bodyText);
    } catch (error) {
        throw new Error('The payment service returned invalid JSON. Please try again.');
    }
}

async function startFiatPayment() {
    const ngoId = document.getElementById('ngo_id').value;
    const amountValue = document.getElementById('amount').value;
    const amount = Number(amountValue);

    if (!ngoId) {
        alert('Please select an NGO.');
        return;
    }

    if (!amountValue || Number.isNaN(amount) || amount <= 0) {
        alert('Please enter a valid amount.');
        return;
    }

    try {
        const response = await fetch('/donor/create-fiat-order', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ngo_id: ngoId, amount }),
        });
        const result = await readJsonResponse(response);
        if (!response.ok || !result.ok) {
            throw new Error(result.message || 'Unable to create fiat order.');
        }

        openFiatGatewayModal(result);
    } catch (error) {
        console.error('Fiat order creation failed:', error);
        alert(error.message || 'Unable to start UPI/Card payment.');
    }
}

async function completeFiatPayment() {
    if (!currentFiatOrder) {
        alert('No fiat order is active. Please start again.');
        return;
    }

    const completeBtn = document.getElementById('completeFiatPaymentBtn');
    if (completeBtn) {
        completeBtn.disabled = true;
        completeBtn.textContent = 'Verifying Payment...';
    }
    setGatewayStatus(3);

    try {
        const response = await fetch('/donor/verify-fiat-payment', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                order_id: currentFiatOrder.order_id,
                checkout_method: selectedCheckoutMethod,
            }),
        });
        const result = await readJsonResponse(response);
        if (!response.ok || !result.ok) {
            throw new Error(result.message || 'Fiat payment verification failed.');
        }

        const successPanel = document.getElementById('gatewaySuccessPanel');
        const successMessage = document.getElementById('gatewaySuccessMessage');
        if (successPanel && successMessage) {
            successMessage.textContent = `Transaction ${result.transaction_id} completed successfully. Donation saved and ready in your history.`;
            successPanel.hidden = false;
        }

        setTimeout(() => {
            window.location.href = result.redirect_url || '/donor/dashboard';
        }, 1200);
    } catch (error) {
        console.error('Fiat payment verification failed:', error);
        alert(error.message || 'Unable to verify UPI/Card payment.');
        if (completeBtn) {
            completeBtn.disabled = false;
            completeBtn.textContent = 'Complete UPI/Card Payment';
        }
        setGatewayStatus(2);
    }
}

async function handleDonationSubmit(e) {
    e.preventDefault();
    const form = document.getElementById('donationForm');
    const paymentMethod = document.getElementById('payment_method').value;
    const amountValue = document.getElementById('amount').value;
    const txInput = document.getElementById('transaction_hash');

    if (paymentMethod === 'Ethereum') {
        if (!userAccount) {
            const connected = await connectWallet();
            if (!connected) return;
        }

        const walletAddress = getSelectedNGOWallet();
        if (!walletAddress) {
            alert('Selected NGO does not have a wallet address set. Please update NGO details.');
            return;
        }

        if (!web3.utils.isAddress(walletAddress)) {
            alert('Selected NGO wallet address is not a valid Ethereum address. Please ask the NGO/admin to update it.');
            return;
        }

        if (walletAddress.toLowerCase() === (userAccount || '').toLowerCase()) {
            alert('The selected NGO wallet is the same as your connected wallet. Please verify the NGO wallet address or use another payment method.');
            return;
        }

        const amount = Number(amountValue);
        if (!amountValue || isNaN(amount) || amount <= 0) {
            alert('Please enter a valid amount.');
            return;
        }

        const donationSummary = [
            'Review donation before MetaMask opens:',
            '',
            'Network: Sepolia',
            'Amount: ' + amount + ' SepoliaETH',
            'Recipient: ' + walletAddress,
            '',
            'Only continue if this amount is in ETH, not INR.'
        ].join('\n');
        if (!confirm(donationSummary)) {
            return;
        }

        if (!web3) {
            web3 = new Web3(getEthereumProvider());
        }

        try {
            const provider = getEthereumProvider();
            const switched = await switchToSepolia(provider);
            if (!switched) return;

            const value = web3.utils.toHex(web3.utils.toWei(amount.toString(), 'ether'));
            const txParams = {
                from: userAccount,
                to: walletAddress,
                value,
                chainId: TARGET_CHAIN_ID,
                data: '0x',
            };

            try {
                const estimatedGas = await provider.request({
                    method: 'eth_estimateGas',
                    params: [txParams],
                });
                txParams.gas = estimatedGas;
            } catch (gasError) {
                console.warn('MetaMask will estimate gas:', gasError);
            }

            const txHash = await provider.request({
                method: 'eth_sendTransaction',
                params: [txParams],
            });
            txInput.value = txHash;
            form.submit();
        } catch (error) {
            console.error('Ethereum donation failed:', error);
            alert('Ethereum transaction failed or was rejected.');
        }
        return;
    }

    txInput.value = '';
    await startFiatPayment();
}

function renderChart(canvasId, labels, data, labelText, color) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !labels || !data) return;

    new Chart(canvas, {
        type: 'line',
        data: {
            labels,
            datasets: [{
                label: labelText,
                data,
                borderColor: color,
                backgroundColor: color,
                fill: false,
                tension: 0.25,
                pointRadius: 4,
            }],
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: { mode: 'index', intersect: false },
            },
            scales: {
                x: { title: { display: true, text: 'Date' } },
                y: { title: { display: true, text: 'Amount' }, beginAtZero: true },
            },
        },
    });
}

function initializeCharts() {
    if (typeof donorChartLabels !== 'undefined' && document.getElementById('donorChart')) {
        renderChart('donorChart', donorChartLabels, donorChartValues, 'Donation Amount', 'rgba(37, 99, 235, 0.8)');
    }
    if (typeof expenseChartLabels !== 'undefined' && document.getElementById('expenseChart')) {
        renderChart('expenseChart', expenseChartLabels, expenseChartValues, 'Expense Amount', 'rgba(16, 185, 129, 0.8)');
    }
    if (typeof adminChartLabels !== 'undefined' && document.getElementById('adminChart')) {
        renderChart('adminChart', adminChartLabels, adminChartValues, 'Donations by NGO', 'rgba(245, 158, 11, 0.8)');
    }
}

async function loadNGOs() {
    const ngosList = document.getElementById('ngosList');
    if (!ngosList) return;

    try {
        const response = await fetch('/api/ngos');
        const ngos = await response.json();
        ngosList.innerHTML = '';

        ngos.forEach(ngo => {
            const ngoCard = document.createElement('div');
            ngoCard.className = 'ngo-item';
            ngoCard.innerHTML = `
                <h4>${ngo.ngo_name}</h4>
                <p>${ngo.description}</p>
                <span class="verified-badge">${ngo.verified ? 'Verified' : 'Pending'}</span>
            `;
            ngosList.appendChild(ngoCard);
        });
    } catch (error) {
        console.error('Error loading NGOs:', error);
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const loginRoleInput = document.getElementById('role');
    const loginRoleCards = document.querySelectorAll('.login-role-card');
    if (loginRoleInput && loginRoleCards.length) {
        loginRoleCards.forEach(card => {
            card.addEventListener('click', () => {
                const selectedRole = card.dataset.role;
                if (!selectedRole) return;

                loginRoleInput.value = selectedRole;
                loginRoleCards.forEach(item => {
                    const isActive = item === card;
                    item.classList.toggle('active', isActive);
                    item.setAttribute('aria-checked', isActive ? 'true' : 'false');
                });
            });
        });
    }

    const donationForm = document.getElementById('donationForm');
    if (donationForm) {
        donationForm.addEventListener('submit', handleDonationSubmit);
    }

    const ngoSelect = document.getElementById('ngo_id');
    const paymentSelect = document.getElementById('payment_method');
    if (ngoSelect) {
        ngoSelect.addEventListener('change', updateDonationInfo);
    }
    if (paymentSelect) {
        paymentSelect.addEventListener('change', updateDonationInfo);
    }

    document.querySelectorAll('.gateway-method').forEach(button => {
        button.addEventListener('click', () => {
            selectedCheckoutMethod = button.dataset.checkoutMethod || 'UPI';
            updateGatewayMethodButtons(selectedCheckoutMethod);
            updateGatewayPillButtons(selectedCheckoutMethod);
        });
    });

    document.querySelectorAll('.gateway-pill').forEach(button => {
        button.addEventListener('click', () => {
            const action = button.dataset.action;
            const method = button.dataset.checkoutMethod || 'UPI';
            if (action === 'start-fiat') {
                selectedCheckoutMethod = 'UPI';
                updateGatewayMethodButtons(selectedCheckoutMethod);
                updateGatewayPillButtons(selectedCheckoutMethod);
                startFiatPayment();
                return;
            }
            selectedCheckoutMethod = method;
            updateGatewayMethodButtons(selectedCheckoutMethod);
            updateGatewayPillButtons(selectedCheckoutMethod);
        });
    });

    const closeFiatModalBtn = document.getElementById('closeFiatModalBtn');
    if (closeFiatModalBtn) {
        closeFiatModalBtn.addEventListener('click', closeFiatGatewayModal);
    }

    const cancelFiatPaymentBtn = document.getElementById('cancelFiatPaymentBtn');
    if (cancelFiatPaymentBtn) {
        cancelFiatPaymentBtn.addEventListener('click', closeFiatGatewayModal);
    }

    const completeFiatPaymentBtn = document.getElementById('completeFiatPaymentBtn');
    if (completeFiatPaymentBtn) {
        completeFiatPaymentBtn.addEventListener('click', completeFiatPayment);
    }

    document.querySelectorAll('[data-close-fiat-modal="true"]').forEach(node => {
        node.addEventListener('click', closeFiatGatewayModal);
    });

    updateDonationInfo();

    const connectBtn = document.getElementById('connectWalletBtn');
    if (connectBtn) {
        connectBtn.addEventListener('click', connectWallet);
    }

    initializeCharts();
    loadNGOs();
});

if (typeof window.ethereum !== 'undefined') {
    window.ethereum.on('accountsChanged', function(accounts) {
        if (accounts.length > 0) {
            userAccount = accounts[0];
            updateWalletInfo();
        }
    });
}
