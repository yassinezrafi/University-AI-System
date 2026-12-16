import java.util.Scanner;

public class pgcdppcm {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        System.out.print("Enter 2 entier ");
        int a = scanner.nextInt();
        int b = scanner.nextInt();
        System.out.println("le pgcd " + pgcd(a, b));
        System.out.println("le ppcm " + ppcm(a, b));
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
        return (a * b) / pgcd(a, b);
    }
}
