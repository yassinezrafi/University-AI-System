SET SERVEROUTPUT ON;

DECLARE
    v_codp PRODUIT.CODP%TYPE := 101;
    v_lib  PRODUIT.LIB%TYPE;
    v_prix PRODUIT.PU%TYPE;
BEGIN
    SELECT LIB, PU
    INTO v_lib, v_prix
    FROM PRODUIT
    WHERE CODP = v_codp;

    DBMS_OUTPUT.PUT_LINE('Libelle : ' || v_lib);
    DBMS_OUTPUT.PUT_LINE('Prix actuel : ' || v_prix || ' DT');
    DBMS_OUTPUT.PUT_LINE('Prix +10% : ' || ROUND(v_prix * 1.10, 2) || ' DT');
END;
/

DECLARE
    v_codp  PRODUIT.CODP%TYPE := 107;
    v_qtes  PRODUIT.QTES%TYPE;
    v_seuil PRODUIT.SEUIL%TYPE;
BEGIN
    SELECT QTES, SEUIL
    INTO v_qtes, v_seuil
    FROM PRODUIT
    WHERE CODP = v_codp;

    IF v_qtes < v_seuil THEN
        DBMS_OUTPUT.PUT_LINE('Stock insuffisant');
    ELSE
        DBMS_OUTPUT.PUT_LINE('Stock suffisant');
    END IF;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('Produit inexistant (code ' || v_codp || ').');
END;
/

DECLARE
    v_nb NUMBER := 0;
BEGIN
    FOR r IN (
        SELECT CODP, LIB, QTES, SEUIL
        FROM PRODUIT
        WHERE QTES < SEUIL
        ORDER BY CODP
    ) LOOP
        v_nb := v_nb + 1;
        DBMS_OUTPUT.PUT_LINE(
            'Code : ' || r.CODP ||
            ' | Libelle : ' || r.LIB ||
            ' | Stock : ' || r.QTES ||
            ' | Seuil : ' || r.SEUIL
        );
    END LOOP;

    DBMS_OUTPUT.PUT_LINE('Nombre de produits concernes : ' || v_nb);
END;
/
