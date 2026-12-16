
DECLARE
    s EMP.ENAME%TYPE;
BEGIN
    SELECT ENAME
    INTO s
    FROM EMP
    WHERE EMPNO = 7839;

    DBMS_OUTPUT.PUT_LINE('Employe 7839 : ' || s);
END;
/

DECLARE
    s1 DEP%ROWTYPE;
BEGIN
    SELECT *
    INTO s1
    FROM DEP
    WHERE DNAME = 'SALES';

    DBMS_OUTPUT.PUT_LINE(
        'Departement : ' || s1.DEPTNO || ' | ' || s1.DNAME || ' | ' || s1.LOC
    );
END;
/

DECLARE
    NUMROW NUMBER;
BEGIN
    UPDATE EMP
    SET SAL = SAL + 200
    WHERE DEPTNO = (
        SELECT DEPTNO
        FROM DEP
        WHERE DNAME = 'SALES'
    );

    NUMROW := SQL%ROWCOUNT;
    DBMS_OUTPUT.PUT_LINE('Nombre d''employes modifies : ' || NUMROW);
    COMMIT;
END;
/

DECLARE
    S2 EMP%ROWTYPE;
BEGIN
    SELECT *
    INTO S2
    FROM EMP
    WHERE EMPNO = (
        SELECT MAX(EMPNO)
        FROM EMP
    );

    INSERT INTO PERSONNE (NOM)
    VALUES (S2.ENAME);

    DBMS_OUTPUT.PUT_LINE('Employe ajoute dans PERSONNE : ' || S2.ENAME);
    COMMIT;
END;
/

DECLARE
    CURSOR c_emp IS
        SELECT ENAME
        FROM EMP
        WHERE SAL > 2000 AND DEPTNO = 30;
BEGIN
    FOR e IN c_emp LOOP
        DBMS_OUTPUT.PUT_LINE(e.ENAME);
    END LOOP;
END;
/

ALTER TABLE DEP
ADD (NBEMP NUMBER(2) DEFAULT 0);

DECLARE
    CURSOR C_DEP IS
        SELECT *
        FROM DEP;
    v_nb NUMBER(2);
BEGIN
    FOR e1 IN C_DEP LOOP
        SELECT COUNT(*)
        INTO v_nb
        FROM EMP
        WHERE DEPTNO = e1.DEPTNO;

        UPDATE DEP
        SET NBEMP = v_nb
        WHERE DEPTNO = e1.DEPTNO;
    END LOOP;
    COMMIT;
END;
/

DECLARE
    CURSOR c_dep IS
        SELECT DEPTNO, DNAME
        FROM DEP
        ORDER BY DEPTNO ASC;

    CURSOR c_emp (p_deptno DEP.DEPTNO%TYPE) IS
        SELECT EMPNO, ENAME
        FROM EMP
        WHERE DEPTNO = p_deptno
        ORDER BY EMPNO ASC;

    v_nb NUMBER;
BEGIN
    FOR r_dep IN c_dep LOOP
        DBMS_OUTPUT.PUT_LINE('Departement : ' || r_dep.DNAME);
        DBMS_OUTPUT.PUT_LINE(RPAD('Numero Employe', 18) || 'Nom Employe');

        v_nb := 0;
        FOR r_emp IN c_emp(r_dep.DEPTNO) LOOP
            v_nb := v_nb + 1;
            DBMS_OUTPUT.PUT_LINE(RPAD(TO_CHAR(r_emp.EMPNO), 18) || r_emp.ENAME);
        END LOOP;

        DBMS_OUTPUT.PUT_LINE('Nombre d''employes : ' || v_nb);
        DBMS_OUTPUT.PUT_LINE('----------------------------------------');
    END LOOP;
END;
/

DECLARE
    CURSOR c_pilote IS
        SELECT SALAIRE
        FROM PILOTE
        WHERE AGE BETWEEN 30 AND 40;

    v_somme NUMBER(10, 2) := 0;
    v_nb    NUMBER := 0;
    v_moy   NUMBER(10, 2);
BEGIN
    FOR r_pilote IN c_pilote LOOP
        v_somme := v_somme + r_pilote.SALAIRE;
        v_nb    := v_nb + 1;
    END LOOP;

    IF v_nb > 0 THEN
        v_moy := v_somme / v_nb;
        DBMS_OUTPUT.PUT_LINE(
            'Moyenne des salaires (30-40 ans) : ' || ROUND(v_moy, 2)
        );
    ELSE
        DBMS_OUTPUT.PUT_LINE('Aucun pilote trouve entre 30 et 40 ans.');
    END IF;
END;
/

DECLARE
    CURSOR c_client IS
        SELECT NOM, PRENOM, VILLE, DATEN
        FROM CLIENT;

    v_nb NUMBER := 0;
BEGIN
    FOR r_cli IN c_client LOOP
        INSERT INTO PERSONNE (NOM, PRENOM, VILLE, DATEN)
        VALUES (r_cli.NOM, r_cli.PRENOM, r_cli.VILLE, r_cli.DATEN);
        v_nb := v_nb + 1;
    END LOOP;

    COMMIT;
    DBMS_OUTPUT.PUT_LINE('Nombre de clients copies dans PERSONNE : ' || v_nb);
END;
/
