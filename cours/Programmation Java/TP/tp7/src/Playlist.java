public class Playlist {
    private String titre;
    private int duree;

    public Playlist(String titre, int duree) {
        this.titre = titre;
        this.duree = duree;
    }

    public String getTitre() {
        return titre;
    }

    public void setDuree(int duree) {
        this.duree = duree;
    }

    public String toString() {
        return titre + " (" + duree + " minutes)";
    }
}
