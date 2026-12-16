    const nomInput = document.getElementById('nomInput');
    const phoneInput = document.getElementById('phoneInput');
    const emailInput = document.getElementById('emailInput');
    const nomErreur = document.getElementById('nomerreur');
    const phoneErreur = document.getElementById('phoneerreur');
    const idErreur = document.getElementById('iderreur');

    function setFieldState(input, errorEl, message) {
        errorEl.textContent = message;
        input.classList.toggle('is-invalid', message !== '');
        input.classList.toggle('is-valid', message === '');
    }
    function validateNom() {
        const val = nomInput.value.trim();
        if (val === '') {
            setFieldState(nomInput, nomErreur, 'Veuillez entrer votre nom et prénom.');
            return false;
        }
        setFieldState(nomInput, nomErreur, '');
        return true;
    }

    function validatePhone() {
        const val = phoneInput.value.trim();
        if (val === '') {
            setFieldState(phoneInput, phoneErreur, 'Veuillez entrer votre numéro de téléphone.');
            return false;
        }
        for (let i = 0; i < val.length; i++) {
            if (val[i] < '0' || val[i] > '9') {
                setFieldState(phoneInput, phoneErreur, 'Le numéro doit contenir uniquement des chiffres.');
                return false;
            }
        }
        if (val[0] !== '5' && val[0] !== '7' && val[0] !== '9') {
            setFieldState(phoneInput, phoneErreur, 'Le numéro doit commencer par 5, 7 ou 9.');
            return false;
        }
        if (val.length !== 8) {
            setFieldState(phoneInput, phoneErreur, 'Le numéro doit contenir exactement 8 chiffres.');
            return false;
        }
        setFieldState(phoneInput, phoneErreur, '');
        return true;
    }
    function validateEmail() {
        const val = emailInput.value.trim();
        if (val === '') {
            setFieldState(emailInput, idErreur, 'Veuillez entrer votre adresse e-mail.');
            return false;
        }
        const atIndex = val.indexOf('@');
        const dotIndex = val.lastIndexOf('.');
        if (
            val.includes(' ') ||
            atIndex <= 0 ||
            atIndex !== val.lastIndexOf('@') ||
            dotIndex <= atIndex + 1 ||
            dotIndex === val.length - 1
        ) {
            setFieldState(emailInput, idErreur, 'Adresse e-mail invalide.');
            return false;
        }
        setFieldState(emailInput, idErreur, '');
        return true;
    }

    nomInput.addEventListener('blur', validateNom);
    phoneInput.addEventListener('blur', validatePhone);
    emailInput.addEventListener('blur', validateEmail);



