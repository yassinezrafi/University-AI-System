import java.util.Scanner;

public class minmax {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        System.out.println("donner trois entier");
        int a = scanner.nextInt();
        int b = scanner.nextInt();
        int c = scanner.nextInt();
        int max = max(a, b, c);
        int min = min(max, b, c);
        System.out.println("maximum =" + max);
        System.out.println("minimum =" + min);
    }

    public static int max(int a, int b, int c) {
        int max;
        if (a > b) {
            max = a;
        } else {
            max = b;
        }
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
    
}
