
import java.util.Scanner;
public class fin {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        int choix = 1000000;

        while (choix != 0) {
            System.out.println("========== MENU DE CALCUL ==========");
            System.out.println("1. Calculer le maximum de trois entiers");
            System.out.println("2. Calculer le minimum de trois entiers");
            System.out.println("3. Calculer le PGCD de deux entiers");
            System.out.println("4. Calculer le PPCM de deux entiers");
            System.out.println("0. Quitter");
            System.out.print("Votre choix : ");
            choix = scanner.nextInt();
            switch (choix) {
                case 0:
                    break;
                case 1: {
                    int a = scanner.nextInt();
                    int b = scanner.nextInt();
                    int c = scanner.nextInt();
                    System.out.println("maximum = " + max(a, b, c));
                    break;
                }
                case 2: {
                    int a = scanner.nextInt();
                    int b = scanner.nextInt();
                    int c = scanner.nextInt();
                    System.out.println("minimum = " + min(a, b, c));
                    break;
                }
                case 3: {
                    int a = scanner.nextInt();
                    int b = scanner.nextInt();
                    System.out.println("Le PGCD = " + pgcd(a, b));
                    break;}
                case 4: {
                    int a = scanner.nextInt();
                    int b = scanner.nextInt();
                    System.out.println("Le PPCM = " + ppcm(a, b));
                    break;}
                default:
                    System.out.println("Choix invalide");
                    break;}}}

    public static int max(int a, int b, int c) {
        int max;
        if (a > b) {
            max = a;
        } else {
            max = b;}
        if (max > c) {
            return max;
        } else {
            return c;
        }
    }

    public static int min(int a, int b, int c) {
        int min;

        if (a < b) {
            min = a;
        } else {
            min = b;
        }

        if (min < c) {
            return min;
        } else {
            return c;
        }
    }

    public static int pgcd(int a, int b) {
        while (b != 0) {
            int temp = b;
            b = a % b;
            a = temp;
        }

        return a;
    }

    public static int ppcm(int a, int b) {
        if (a == 0 || b == 0) {
            return 0;
        }

        return (a / pgcd(a, b)) * b;
    }
}
