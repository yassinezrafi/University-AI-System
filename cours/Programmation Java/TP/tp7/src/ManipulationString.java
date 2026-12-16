public class ManipulationString {
    public static void main(String[] args) {
        String ville = "Mahdia";
        String activite = "Visite guidée";
        String texte = "Java et la POO";

        System.out.println("1. Longueur de ville : " + ville.length());
        System.out.println("2. Premier caractère de ville : " + ville.charAt(0));
        System.out.println("3. Trois premiers caractères : " + ville.substring(0, 3));
        System.out.println("4. Concaténation : " + ville.concat(" - ").concat(activite));

        if (ville.equals(activite)) {
            System.out.println("5. Comparaison : les deux chaînes sont identiques");
        } else {
            System.out.println("5. Comparaison : les deux chaînes sont différentes");
        }

        int nombre = 2026;
        String nombreEnString = String.valueOf(nombre);
        System.out.println("6. Conversion en String : " + nombreEnString);

        String chaineNombre = "42";
        int valeurEntiere = Integer.parseInt(chaineNombre);
        System.out.println("7. Conversion en int : " + valeurEntiere);

        System.out.println("8. Majuscules : " + ville.toUpperCase());

        String copieVille = ville;
        System.out.println("9. Copie de ville : " + copieVille);
        System.out.println("Texte : " + texte);
    }
}
