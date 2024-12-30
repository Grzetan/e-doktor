import { Component, OnInit, ElementRef, ViewChild } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { EngineOutput, Message } from 'src/app/interfaces';
import { ApiService } from 'src/app/services/api.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements OnInit {
  @ViewChild('scrollContainer') private scrollContainer!: ElementRef;
  @ViewChild('messageInput') private messageInputRef!: ElementRef;
  interactionHash: string | null;
  message: string = "";
  messages: Message[] = [{ author: "AI", message: "Witaj, podaj swoje objawy" }];
  blockedInput: boolean = false;
  showLoading: boolean = false;
  accepted: boolean = false;
  isSidePanelOpen: boolean = false;
  engine_output: EngineOutput | undefined = undefined

  constructor(private route: ActivatedRoute, private api: ApiService, private router: Router) { }

  async ngOnInit() {
    this.interactionHash = this.route.snapshot.paramMap.get('hash');
    if(!this.interactionHash){
      let res = await this.api.startChat()
      this.router.navigate([res.hash])
    }else{
      let res = await this.api.getMessages(this.interactionHash!)
      this.messages = this.messages.concat(res)
    }
    this.scrollToBottom()
    console.log(this.engine_output)
  }

  async ngAfterViewChecked(){
    this.scrollToBottom()
  }


  async sendMessage() {
    if(this.message == ""){
      return
    }
    this.messages.push({ author: "USER", message: this.message })
    this.blockedInput = true;
    this.showLoading = true;
    let res = await this.api.sendMessage(this.interactionHash!, this.message);;
    if (res) {
      if (res.is_final) {
        this.messages.push({ author: "AI", message: "Oto najbardziej prawdopodobne choroby:" })
        let formatted = res.ranking.map((item: any) => { return `${item.name}: ${(item.final_score * 100).toFixed(1)}%` }).join("\n")
        this.messages.push({ author: "AI", message: formatted })
        this.messages.push({ author: "AI", message: "Dziękuje za skorzystanie z diagnozy" })
        this.showLoading = false;
      } else {
        this.messages.push({ author: "AI", message: res.output });
        this.engine_output = res.engine_output;
        console.log(this.engine_output)
        this.blockedInput = false;
        this.showLoading = false;
      }
    }
    this.scrollToBottom()
    this.message = "";
  }

  private scrollToBottom(): void {
    this.messageInputRef.nativeElement.focus();
    this.scrollContainer.nativeElement.scrollTop = this.scrollContainer.nativeElement.scrollHeight;
  }

  accept(){
    this.accepted = true;
  }

  toggleSidePanel(): void {
    this.isSidePanelOpen = !this.isSidePanelOpen;
  }

}
