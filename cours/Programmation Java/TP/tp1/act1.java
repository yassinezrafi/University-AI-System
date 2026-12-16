
import java.util.Scanner;
import java.util.ArrayList;
public class act1 {

    static ArrayList<Integer> ids = new ArrayList<Integer>();
    static ArrayList<String> references = new ArrayList<String>();
    static ArrayList<String> noms = new ArrayList<String>();
    static ArrayList<Double> prix = new ArrayList<Double>();

    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);

        ids.add(0);
        references.add("Prelt50");
        noms.add("PC Portable Dell Vostro 3500");
        prix.add(1999.0);

        ids.add(1);
        references.add("ÉeB21");
        noms.add("Écouteur JBL T125BT");
        prix.add(129.0);

        ids.add(2);
        references.add("SpNo2");
        noms.add("Smartphone INFINIX Hot 10");
        prix.add(439.0);

        ids.add(3);
        references.add("Mu8a3");
        noms.add("Micro Casque 588 Filaire");
        prix.add(9.900);

        ids.add(4);
        references.add("SpA4");
        noms.add("Smartphone NOKIA C1");
        prix.add(185.0);

        System.out.println("0: Gérant");
        System.out.println("1: Client");
        System.out.print("Votre choix : ");
        int c = scanner.nextInt();

        if (c == 0) {
            System.out.println("0: Ajouter un article");
            System.out.println("1: Modifier un article");
            System.out.println("2: Consulter les articles");
            System.out.println("3: Supprimer un article");

            int choix = scanner.nextInt();
            if (choix == 0) {
                scanner.nextLine();
                System.out.println("Donner le nom du produit");
                String nom = scanner.nextLine();

                System.out.println("Donner le prix du produit");
                double prix = scanner.nextDouble();
                ajouterArticle(nom, prix);}
            else if (choix ==1){ }
        } else if (c == 1) {
            System.out.println("Bonjour cher/chère client(e)");
        } else {
            System.out.println("Cette action n'est pas autorisée");}

        scanner.close();
                for (int i = 0; i < ids.size(); i++) {
            System.out.print("ID " + ids.get(i) + " ");
            System.out.print("references " + references.get(i) + " ");
            System.out.print("noms " + noms.get(i) + " ");
            System.out.println("prix " + prix.get(i)); }}

    public static String genererReference(String nom, Integer id) {
        int d = nom.length();
        String ch = "";

        for (int i = 0; i < d; i += 5) {
            if (nom.charAt(i)!=' '){
            ch = ch + nom.charAt(i);}}
        return ch+id;}

    public static void ajouterArticle(String nom, Double prixArticle) {
        int id = ids.get(ids.size() - 1) + 1;
        String ref = genererReference(nom, id);

        ids.add(id);
        references.add(ref);
        noms.add(nom);
        prix.add(prixArticle);}
    public static void modifierArticle(String refm,Double prixm){

    int i = 0 ;
    while (references.get(i)!=refm) {
        i=i+1; }
    if (i==ids.size()){
        System.out.println("reference ne existe pas ");}
    else{}
}
}