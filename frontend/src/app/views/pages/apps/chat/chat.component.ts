import { Component, OnInit, AfterViewInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { Message } from 'src/app/interfaces';
import { ApiService } from 'src/app/services/api.service';

@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements OnInit {
  interactionHash: string | null;
  message: string = "";
  messages: Message[] = [{ author: "AI", message: "Witaj, podaj swoje objawy" }];
  blockedInput: boolean = false;

  constructor(private route: ActivatedRoute, private api: ApiService) { }

  async ngOnInit() {
    this.interactionHash = this.route.snapshot.paramMap.get('hash');
    console.log(this.interactionHash)
    // let res = await this.api.getMessages(this.interactionHash!)
    // this.messages = this.messages.concat(res)
  }


  async sendMessage() {
    this.messages.push({ author: "USER", message: this.message })
    let promise = this.api.sendMessage(this.interactionHash!, this.message);
    this.message = "";
    this.blockedInput = true;
    let res = await promise;
    if (res) {
      if (res.is_final) {
        this.messages.push({ author: "AI", message: "Oto najbardziej prawdopodobne choroby:" })
        let formatted = res.ranking.map((item: any) => { return `${item.name}: ${(item.final_score * 100).toFixed(1)}%` }).join("\n")
        this.messages.push({ author: "AI", message: formatted })
        this.messages.push({ author: "AI", message: "Dziękuje za skorzystanie z diagnozy" })
      } else {
        this.messages.push({ author: "AI", message: res.question });
        this.blockedInput = false;
      }
    }
  }

}
