public class Test {
    public static void main(String[] args) {
        Playlist pl1 = new Playlist("Voyage musical", 45);
        Playlist pl2 = new Playlist("Relaxation", 30);

        System.out.println(pl1);
        System.out.println(pl2.getTitre());

        pl1.setDuree(60);
        System.out.println(pl1);
    }
}
