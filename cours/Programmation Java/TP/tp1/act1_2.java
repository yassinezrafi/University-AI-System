import java.util.Scanner;

public class act1_2 {
    public static void main(String[] args) {
		Scanner scanner = new Scanner(System.in);
		
		System.out.println("0: Gérant");
        System.out.println("1: Client");
        System.out.print("Votre choix : ");
		int c = scanner.nextInt();
		
		if (c == 0) {
            System.out.println("0: Ajouter un article");
            System.out.println("1: Modifier un article");
            System.out.println("2: Consulter les articles");
            System.out.println("3: Supprimer un article");
        } else if (c == 1) {
            System.out.println("Bonjour cher/chère client (e)");
        } else {
            System.out.println("Cette action n'est pas autorisée");}
        scanner.close();
    }}