import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;

public class Stock {
    private ArrayList<Element> articleList;

    public Stock() {
        this.articleList = new ArrayList<>();
    }

    public Stock(ArrayList<Element> articleList) {
        this.articleList = articleList;
    }

    public ArrayList<Element> getArticleList() {
        return articleList;
    }

    public void setArticleList(ArrayList<Element> articleList) {
        this.articleList = articleList;
    }

    public int getArticleNb() {
        return articleList.size();
    }

    public Element trouverArticle(String reference) {
        for (Element e : articleList) {
            if (e.getReferenceArticle().equals(reference)) {
                return e;
            }
        }
        return null;
    }

    public void ajouterArticle(Article article, int quantite) {
        articleList.add(new Element(article, quantite));
    }

    public void modifierArticle(String reference, String nom, double prix, int quantite) {
        Element e = trouverArticle(reference);
        if (e != null) {
            e.getArticle().setNom(nom);
            e.getArticle().setPrix(prix);
            e.setQuantite(quantite);
        }
    }

    public void supprimerArticle(String reference) {
        Element e = trouverArticle(reference);
        if (e != null) {
            articleList.remove(e);
        }
    }

    public void retirerArticle(String reference, int quantite) {
        Element e = trouverArticle(reference);
        if (e != null) {
            if (e.getQuantite() <= quantite) {
                articleList.remove(e);
            } else {
                e.setQuantite(e.getQuantite() - quantite);
            }
        }
    }

    public String toString(Element[] articleTable) {
        String articleDescription = "";
        for (int i = 0; i < articleTable.length; i++)
            articleDescription += articleTable[i].toString() + " \n ";
        return articleDescription;
    }

    public Element[] filtrerPrix() {
        Element[] articleTable = new Element[getArticleNb()];
        for (int i = 0; i < getArticleNb(); i++) {
            articleTable[i] = articleList.get(i);
        }
        Arrays.sort(articleTable, new SortbyPrice());
        return articleTable;
    }

    public void afficherCroissant() {
        Element[] articleTable = filtrerPrix();
        System.out.println(toString(articleTable));
    }

    public void afficherDecroissant() {
        Element[] articleTable = filtrerPrix();
        Arrays.sort(articleTable,
                Collections.reverseOrder(new SortbyPrice()));
        System.out.println(toString(articleTable));
    }

    @Override
    public String toString() {
        String s = "";
        for (Element e : articleList) {
            s += e.toString() + "\n";
        }
        return s;
    }
}
