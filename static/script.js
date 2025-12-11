document.addEventListener('DOMContentLoaded', function() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(btn.dataset.tab).classList.add('active');
        });
    });

    const registerForm = document.getElementById('register-form');
    const registerResult = document.getElementById('register-result');

    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const formData = new FormData(registerForm);
        const data = {
            device_name: formData.get('device_name'),
            serial_number: formData.get('serial_number'),
            purchase_date: formData.get('purchase_date'),
            warranty_period_months: parseInt(formData.get('warranty_period_months')) || 12,
            customer_name: formData.get('customer_name'),
            customer_email: formData.get('customer_email'),
            customer_phone: formData.get('customer_phone') || null
        };

        try {
            const response = await fetch('/api/warranty/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            registerResult.classList.remove('hidden', 'success', 'error');

            if (response.ok) {
                registerResult.classList.add('success');
                registerResult.innerHTML = `
                    <strong>Registration Successful!</strong>
                    <div class="warranty-details">
                        <p><strong>Device:</strong> ${result.registration.device_name}</p>
                        <p><strong>Serial Number:</strong> ${result.registration.serial_number}</p>
                        <p><strong>Warranty Period:</strong> ${result.registration.warranty_period_months} months</p>
                        <p><strong>Registered:</strong> ${new Date(result.registration.registered_at).toLocaleDateString()}</p>
                    </div>
                `;
                registerForm.reset();
            } else {
                registerResult.classList.add('error');
                registerResult.innerHTML = `<strong>Error:</strong> ${result.error}`;
            }
        } catch (error) {
            registerResult.classList.remove('hidden');
            registerResult.classList.add('error');
            registerResult.innerHTML = `<strong>Error:</strong> Could not connect to server`;
        }
    });

    const lookupForm = document.getElementById('lookup-form');
    const lookupResult = document.getElementById('lookup-result');

    lookupForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const serialNumber = document.getElementById('lookup_serial').value;

        try {
            const response = await fetch(`/api/warranty/${encodeURIComponent(serialNumber)}`);
            const result = await response.json();
            
            lookupResult.classList.remove('hidden', 'success', 'error', 'info');

            if (response.ok) {
                const reg = result.registration;
                const purchaseDate = new Date(reg.purchase_date);
                const expiryDate = new Date(purchaseDate);
                expiryDate.setMonth(expiryDate.getMonth() + reg.warranty_period_months);
                const isExpired = expiryDate < new Date();

                lookupResult.classList.add(isExpired ? 'error' : 'info');
                lookupResult.innerHTML = `
                    <strong>Warranty ${isExpired ? 'Expired' : 'Active'}</strong>
                    <div class="warranty-details">
                        <p><strong>Device:</strong> ${reg.device_name}</p>
                        <p><strong>Serial Number:</strong> ${reg.serial_number}</p>
                        <p><strong>Purchase Date:</strong> ${purchaseDate.toLocaleDateString()}</p>
                        <p><strong>Warranty Period:</strong> ${reg.warranty_period_months} months</p>
                        <p><strong>Expiry Date:</strong> ${expiryDate.toLocaleDateString()}</p>
                        <p><strong>Customer:</strong> ${reg.customer_name}</p>
                        <p><strong>Email:</strong> ${reg.customer_email}</p>
                        ${reg.customer_phone ? `<p><strong>Phone:</strong> ${reg.customer_phone}</p>` : ''}
                    </div>
                `;
            } else {
                lookupResult.classList.add('error');
                lookupResult.innerHTML = `<strong>Not Found:</strong> ${result.error}`;
            }
        } catch (error) {
            lookupResult.classList.remove('hidden');
            lookupResult.classList.add('error');
            lookupResult.innerHTML = `<strong>Error:</strong> Could not connect to server`;
        }
    });
});